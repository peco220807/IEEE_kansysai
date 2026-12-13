"""Builds the synthetic boards and the labelled ambiguous commands (Section 5, Benchmark)."""

import random

import config as C
import matcher

def make_board(board_id, rng):
    n_cards = rng.randint(C.MIN_CARDS, C.MAX_CARDS)
    all_titles = [(v, o, n) for v in C.TITLE_VERBS for o in C.TITLE_OBJECTS for n in C.TITLE_NOUNS]
    titles = rng.sample(all_titles, n_cards)
    touch_order = list(range(n_cards))
    rng.shuffle(touch_order)  # touch_order[i] = recency rank of card i, 0 = most recent
    cards = []
    for i, title in enumerate(titles):
        cards.append({
            "id": f"B{board_id:02d}-C{i:02d}",
            "title": " ".join(title),
            "column": rng.choice(C.COLUMNS),
            "assignee": rng.choice(C.PEOPLE),
            "due": rng.choice(C.DAYS),
            "recency_rank": touch_order[i],
        })
    return {"id": f"B{board_id:02d}", "cards": cards}


def add_typo(word, rng):
    """One keyboard-style typo: swap two neighbouring letters, drop one, or double one."""
    i = rng.randrange(len(word) - 1)
    kind = rng.choice(["swap", "drop", "double"])
    if kind == "swap":
        return word[:i] + word[i + 1] + word[i] + word[i + 2:]
    if kind == "drop":
        return word[:i] + word[i + 1:]
    return word[:i] + word[i] + word[i:]


def make_reference(card, rng):
    words = card["title"].split()
    n_words = rng.choice([1, 2])
    keep = sorted(rng.sample(range(3), n_words))
    ref_words = [words[i] for i in keep]
    long_words = [i for i, w in enumerate(ref_words) if len(w) >= 4]
    has_typo = bool(long_words) and rng.random() < C.P_TYPO
    if has_typo:
        j = rng.choice(long_words)
        ref_words[j] = add_typo(ref_words[j], rng)
    ref = " ".join(ref_words)
    if rng.random() < 0.3:
        ref += " " + rng.choice(["task", "card", "ticket"])
    qualifier = None
    r = rng.random()
    if r < C.P_PERSON_QUALIFIER:
        ref = f"{card['assignee']}'s {ref}"
        qualifier = "person"
    elif r < C.P_PERSON_QUALIFIER + C.P_COLUMN_QUALIFIER:
        ref = f"{ref} in {card['column']}"
        qualifier = "column"
    return ref, has_typo, qualifier


def make_target(action, card, rng):
    if action == "move":
        return rng.choice([c for c in C.COLUMNS if c != card["column"]])
    if action == "assign":
        return rng.choice([p for p in C.PEOPLE if p != card["assignee"]])
    if action == "edit_due":
        return rng.choice([d for d in C.DAYS if d != card["due"]])
    return None


def pick_gold(board, used, rng):
    free = [c for c in board["cards"] if c["id"] not in used]
    recent = [c for c in free if c["recency_rank"] < C.N_RECENT]
    if recent and rng.random() < C.P_GOLD_FROM_RECENT:
        return rng.choice(recent)
    return rng.choice(free)


def make_command(board, used, rng):
    """Draw commands until one is ambiguous (two or more candidates) and contains the gold card."""
    for _ in range(1000):
        gold = pick_gold(board, used, rng)
        action = rng.choice(list(C.ACTIONS))
        ref, has_typo, qualifier = make_reference(gold, rng)
        target = make_target(action, gold, rng)
        text = rng.choice(matcher.TEMPLATES[action]).format(ref=ref, target=target)
        # Small grammar fixes: "the dana's bug" -> "dana's bug", "bug card card" -> "bug card".
        text = text.replace(f"the {gold['assignee']}'s", f"{gold['assignee']}'s")
        text = text.replace(" card card", " card")
        cands = matcher.candidates(text, board)
        ids = [c["id"] for c in cands]
        if len(cands) >= 2 and gold["id"] in ids:
            used.add(gold["id"])
            return {
                "text": text, "ref": ref, "target": target, "action": action, "reversibility": C.ACTIONS[action],
                "gold": gold["id"], "has_typo": has_typo, "qualifier": qualifier,
                "candidates": ids, "probs": [round(c["prob"], 6) for c in cands],
            }
    raise RuntimeError(f"could not build an ambiguous command on board {board['id']}")


def split_counts(n_commands, n_boards):
    """Spread n_commands over n_boards as evenly as possible, e.g. 50 over 8 -> 6,6,6,6,6,6,7,7."""
    base, extra = divmod(n_commands, n_boards)
    return [base] * (n_boards - extra) + [base + 1] * extra


def build():
    rng = random.Random(C.SEED_BENCHMARK)
    boards = [make_board(b, rng) for b in range(C.N_BOARDS)]
    order = list(range(C.N_BOARDS))
    rng.shuffle(order)
    dev_ids = set(order[:C.N_DEV_BOARDS])
    dev_counts = split_counts(C.N_DEV_COMMANDS, C.N_DEV_BOARDS)
    test_counts = split_counts(C.N_TEST_COMMANDS, C.N_BOARDS - C.N_DEV_BOARDS)

    commands = []
    for b in order:
        board = boards[b]
        split = "dev" if b in dev_ids else "test"
        count = dev_counts.pop() if split == "dev" else test_counts.pop()
        used = set()
        for position in range(count):
            cmd = make_command(board, used, rng)
            cmd.update({"id": f"{board['id']}-Q{position}", "board": board["id"],
                        "split": split, "position": position})
            commands.append(cmd)

    add_user_draws(commands)
    return boards, commands


def add_user_draws(commands):
    """Fix the simulated user's randomness per command in advance.

    u is compared with e: the user answers correctly when u >= e. If the answer is wrong,
    the user picks wrong_choice, a random candidate other than the gold card. Every policy
    and every value of e uses the same draws, so policy comparisons are paired.
    """
    rng = random.Random(C.SEED_USER)
    for cmd in commands:
        cmd["user_u"] = rng.random()
        others = [c for c in cmd["candidates"] if c != cmd["gold"]]
        cmd["user_wrong_choice"] = rng.choice(others)

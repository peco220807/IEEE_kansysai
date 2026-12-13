"""Rule-based candidate generator (Section 5, Candidate generation).

A command is parsed with the templates below into an action, a card reference and a
target. The reference is compared with every card on the board. A card becomes a
candidate if at least one reference word matches a word of its title (exactly or with
one typo). Candidates are scored by title-word overlap, column, assignee and recency,
and the scores are turned into probabilities with a softmax.
"""

import math
import re

import config as C

TEMPLATES = {
    "move": ["move the {ref} to {target}", "move {ref} into {target}",
             "can you shift the {ref} card to {target}", "{ref} goes to {target}"],
    "assign": ["assign the {ref} to {target}", "give {ref} to {target}",
               "{target} should take the {ref}"],
    "edit_due": ["set the due date of the {ref} to {target}", "the {ref} is due {target}",
                 "push the {ref} deadline to {target}"],
    "archive": ["archive the {ref}", "put the {ref} in the archive", "we can archive {ref} now"],
    "delete": ["delete the {ref}", "remove the {ref} card", "get rid of {ref}"],
}

TARGETS = {"move": C.COLUMNS, "assign": C.PEOPLE, "edit_due": C.DAYS}

STOPWORDS = {"the", "a", "an", "task", "card", "ticket"}


def _template_regex(action, template):
    pattern = re.escape(template)
    pattern = pattern.replace(re.escape("the {ref}"), "(?:the )?(?P<ref>.+?)")
    pattern = pattern.replace(re.escape("{ref}"), "(?P<ref>.+?)")
    if action in TARGETS:
        options = "|".join(re.escape(t) for t in TARGETS[action])
        pattern = pattern.replace(re.escape("{target}"), f"(?P<target>{options})")
    return re.compile(f"^{pattern}$")


PARSERS = [(action, _template_regex(action, t))
           for action, templates in TEMPLATES.items() for t in templates]

COLUMN_QUALIFIER = re.compile(r"^(?P<rest>.+) (?:in|from) (?P<column>"
                              + "|".join(re.escape(c) for c in C.COLUMNS) + r")$")
PERSON_QUALIFIER = re.compile(r"^(?P<person>" + "|".join(C.PEOPLE) + r")'s (?P<rest>.+)$")


def parse_command(text):
    """Return (action, reference, target) from the first template that matches the whole text."""
    for action, regex in PARSERS:
        m = regex.match(text)
        if m:
            return action, m.group("ref"), m.groupdict().get("target")
    return None, None, None


def parse_reference(ref):
    """Split a reference into title words, an optional column and an optional person."""
    column = person = None
    m = PERSON_QUALIFIER.match(ref)
    if m:
        person, ref = m.group("person"), m.group("rest")
    m = COLUMN_QUALIFIER.match(ref)
    if m:
        column, ref = m.group("column"), m.group("rest")
    words = [w for w in ref.split() if w not in STOPWORDS]
    return words, column, person


def edit_distance(a, b):
    """Optimal string alignment distance: insertions, deletions, substitutions and swaps of
    neighbouring letters each cost 1."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def word_matches(ref_word, title_word):
    if ref_word == title_word:
        return True
    # Allow one typo, but only for words of 4+ letters, so "bug" never matches "tug".
    return min(len(ref_word), len(title_word)) >= 4 and edit_distance(ref_word, title_word) <= 1


def candidates(text, board):
    """Return the candidate cards for a command, each with its score and probability,
    sorted from most to least probable (ties keep board order)."""
    _, ref, _ = parse_command(text)
    if ref is None:
        return []
    words, column, person = parse_reference(ref)
    n_cards = len(board["cards"])
    scored = []
    for card in board["cards"]:
        title_words = card["title"].split()
        overlap = sum(any(word_matches(w, t) for t in title_words) for w in words)
        if overlap == 0:
            continue
        recency = 1.0 - card["recency_rank"] / (n_cards - 1)
        score = (C.W_TOKEN * overlap
                 + C.W_COLUMN * (column is not None and card["column"] == column)
                 + C.W_PERSON * (person is not None and card["assignee"] == person)
                 + C.W_RECENCY * recency)
        scored.append({"id": card["id"], "score": score})
    if not scored:
        return []
    top = max(s["score"] for s in scored)
    exps = [math.exp((s["score"] - top) / C.SOFTMAX_TEMPERATURE) for s in scored]
    total = sum(exps)
    for s, x in zip(scored, exps):
        s["prob"] = x / total
    scored.sort(key=lambda s: -s["prob"])  # Python's sort is stable, so ties keep board order
    return scored

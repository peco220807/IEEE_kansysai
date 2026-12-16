"""The four policies (Section IV) and the simulation of one session per board."""

POLICIES = ["always_act", "always_ask", "threshold", "proposed"]


def question_cost(k, params):
    """Equation (3): c_q(k) = c_q * (1 + alpha * k)."""
    return params["c_q"] * (1 + params["alpha"] * k)


def error_weight(reversibility, params):
    return params["w_irr"] if reversibility == "irreversible" else params["w_rev"]


def expected_costs(p_max, reversibility, k, e, params):
    """Equations (1) and (2). Returns (E_act, E_ask)."""
    w = error_weight(reversibility, params)
    e_act = (1 - p_max) * w
    e_ask = question_cost(k, params) + e * w
    return e_act, e_ask


def decide_ask(policy, cmd, k, e, params, tau):
    """True if the policy asks a clarifying question for this command."""
    n_candidates = len(cmd["candidates"])
    if n_candidates < 2:
        return False  # unambiguous: every policy acts
    p_max = cmd["probs"][0]
    if policy == "always_act":
        return False
    if policy == "always_ask":
        return True
    if policy == "threshold":
        return p_max < tau
    if policy == "proposed":
        e_act, e_ask = expected_costs(p_max, cmd["reversibility"], k, e, params)
        return e_ask < e_act  # a tie means act
    raise ValueError(policy)


def run_policy(policy, commands, e, params, tau=None):
    """Simulate one policy on a list of commands. Commands on the same board form one
    session, processed in order; k counts the questions this policy has already asked
    in that session. Returns one outcome per command."""
    outcomes = []
    k_by_board = {}
    for cmd in sorted(commands, key=lambda c: (c["board"], c["position"])):
        k = k_by_board.get(cmd["board"], 0)
        ask = decide_ask(policy, cmd, k, e, params, tau)
        if ask:
            q_cost = question_cost(k, params)
            k_by_board[cmd["board"]] = k + 1
            answered_right = cmd["user_u"] >= e
            chosen = cmd["gold"] if answered_right else cmd["user_wrong_choice"]
        else:
            q_cost = 0.0
            chosen = cmd["candidates"][0]  # top candidate
        wrong = chosen != cmd["gold"]
        w = error_weight(cmd["reversibility"], params)
        outcomes.append({
            "id": cmd["id"],
            "asked": ask,
            "question_cost": q_cost,
            "wrong": wrong,
            "irreversible_error": wrong and cmd["reversibility"] == "irreversible",
            "reversible_error": wrong and cmd["reversibility"] == "reversible",
            "cost": q_cost + (w if wrong else 0.0),
        })
    return outcomes

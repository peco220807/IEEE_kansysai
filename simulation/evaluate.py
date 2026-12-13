"""Metrics, choice of tau on the dev split, and paired bootstrap (Section 5, Metrics)."""

import random

import config as C
from policies import run_policy


def metrics(outcomes):
    """Summary metrics. Error rates are per command over all commands in the split, so
    irreversible + reversible error rate = overall error rate."""
    n = len(outcomes)
    questions = sum(o["asked"] for o in outcomes)
    return {
        "n_commands": n,
        "irreversible_errors": sum(o["irreversible_error"] for o in outcomes),
        "reversible_errors": sum(o["reversible_error"] for o in outcomes),
        "irreversible_error_rate": sum(o["irreversible_error"] for o in outcomes) / n,
        "reversible_error_rate": sum(o["reversible_error"] for o in outcomes) / n,
        "questions_per_command": questions / n,
        "questions_per_100": 100 * questions / n,
        "total_cost": sum(o["cost"] for o in outcomes),
        "mean_cost": sum(o["cost"] for o in outcomes) / n,
    }


def choose_tau(dev_commands, e, params):
    """Pick tau from TAU_GRID with the lowest total weighted cost on the dev split.
    Ties go to the smaller tau (fewer questions)."""
    best_tau, best_cost = None, None
    for tau in C.TAU_GRID:
        cost = sum(o["cost"] for o in run_policy("threshold", dev_commands, e, params, tau))
        if best_cost is None or cost < best_cost - 1e-12:
            best_tau, best_cost = tau, cost
    return best_tau


def paired_bootstrap(values_a, values_b, n_resamples, seed):
    """95% percentile CI for mean(a - b), resampling commands with replacement.
    Both lists must be in the same command order."""
    diffs = [a - b for a, b in zip(values_a, values_b)]
    n = len(diffs)
    rng = random.Random(seed)
    means = []
    for _ in range(n_resamples):
        means.append(sum(diffs[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    lo = means[int(0.025 * n_resamples)]
    hi = means[int(0.975 * n_resamples) - 1]
    return sum(diffs) / n, lo, hi

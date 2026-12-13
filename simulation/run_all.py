"""Rebuild every result from scratch:  python3 simulation/run_all.py

Writes everything to simulation/results/. The run is deterministic: the same code and
config give byte-identical result files.
"""

import csv
import json
import os
import platform
from collections import Counter

import benchmark
import config as C
from evaluate import choose_tau, metrics, paired_bootstrap
from policies import POLICIES, run_policy

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def write_csv(name, rows):
    with open(os.path.join(RESULTS, name), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def r4(x):
    return round(x, 4)


def summarize_benchmark(boards, commands):
    """Descriptive statistics of the benchmark and a calibration check of the matcher."""
    rows = []
    for split in ["dev", "test"]:
        cmds = [c for c in commands if c["split"] == split]
        n = len(cmds)
        top_right = [c["candidates"][0] == c["gold"] for c in cmds]
        rows.append({
            "split": split,
            "boards": len({c["board"] for c in cmds}),
            "commands": n,
            "irreversible_share": r4(sum(c["reversibility"] == "irreversible" for c in cmds) / n),
            "typo_share": r4(sum(c["has_typo"] for c in cmds) / n),
            "qualifier_share": r4(sum(c["qualifier"] is not None for c in cmds) / n),
            "mean_candidates": r4(sum(len(c["candidates"]) for c in cmds) / n),
            "median_candidates": sorted(len(c["candidates"]) for c in cmds)[n // 2],
            "mean_p_max": r4(sum(c["probs"][0] for c in cmds) / n),
            "top1_accuracy": r4(sum(top_right) / n),
        })
    write_csv("benchmark_summary.csv", rows)
    write_csv("actions.csv", [
        {"split": s, "action": a, "commands": n}
        for (s, a), n in sorted(Counter((c["split"], c["action"]) for c in commands).items())])

    # Reliability bins over all 200 commands: is p_max close to how often the top card is right?
    bins = []
    edges = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0001]
    for lo, hi in zip(edges, edges[1:]):
        in_bin = [c for c in commands if lo <= c["probs"][0] < hi]
        if in_bin:
            bins.append({
                "p_max_from": lo, "p_max_to": min(hi, 1.0), "commands": len(in_bin),
                "mean_p_max": r4(sum(c["probs"][0] for c in in_bin) / len(in_bin)),
                "top1_accuracy": r4(sum(c["candidates"][0] == c["gold"] for c in in_bin) / len(in_bin)),
            })
    write_csv("calibration.csv", bins)


def main_experiment(commands):
    dev = [c for c in commands if c["split"] == "dev"]
    test = [c for c in commands if c["split"] == "test"]
    params = C.DEFAULTS
    main_rows, boot_rows = [], []
    for e in C.USER_ERROR_RATES:
        tau = choose_tau(dev, e, params)
        outcomes = {}
        for p in POLICIES:
            outcomes[p] = run_policy(p, test, e, params, tau)
            m = metrics(outcomes[p])
            main_rows.append({"e": e, "policy": p, "tau": tau if p == "threshold" else "",
                              **{k: (r4(v) if isinstance(v, float) else v) for k, v in m.items()}})
        for baseline in ["always_act", "always_ask", "threshold"]:
            for measure in ["cost", "irreversible_error", "reversible_error", "asked"]:
                a = [float(o[measure]) for o in outcomes["proposed"]]
                b = [float(o[measure]) for o in outcomes[baseline]]
                mean, lo, hi = paired_bootstrap(a, b, C.N_BOOTSTRAP_MAIN, C.SEED_BOOTSTRAP)
                boot_rows.append({"e": e, "comparison": f"proposed - {baseline}",
                                  "measure": measure, "mean_diff": r4(mean),
                                  "ci95_low": r4(lo), "ci95_high": r4(hi)})
    write_csv("main_results.csv", main_rows)
    write_csv("bootstrap.csv", boot_rows)
    write_main_table(main_rows)


def write_main_table(rows):
    names = {"always_act": "Always-act", "always_ask": "Always-ask",
             "threshold": "Threshold", "proposed": "Reversibility-aware"}
    lines = ["Test split (150 commands), default weights "
             f"w_rev={C.DEFAULTS['w_rev']}, w_irr={C.DEFAULTS['w_irr']}, "
             f"c_q={C.DEFAULTS['c_q']}, alpha={C.DEFAULTS['alpha']}.", "",
             "| e | Policy | Irrev. err. (%) | Rev. err. (%) | Questions / 100 | Total cost |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        name = names[r["policy"]] + (f" (tau={r['tau']})" if r["tau"] != "" else "")
        lines.append(f"| {r['e']} | {name} | {100 * r['irreversible_error_rate']:.1f} | "
                     f"{100 * r['reversible_error_rate']:.1f} | {r['questions_per_100']:.1f} | "
                     f"{r['total_cost']:.1f} |")
    with open(os.path.join(RESULTS, "main_results.md"), "w") as f:
        f.write("\n".join(lines) + "\n")


def sensitivity(commands):
    dev = [c for c in commands if c["split"] == "dev"]
    test = [c for c in commands if c["split"] == "test"]
    rows = []
    for e in C.USER_ERROR_RATES:
        for w_irr in C.GRID_W_IRR:
            for c_q in C.GRID_C_Q:
                for alpha in C.GRID_ALPHA:
                    params = {"w_rev": C.DEFAULTS["w_rev"], "w_irr": w_irr, "c_q": c_q, "alpha": alpha}
                    tau = choose_tau(dev, e, params)
                    out = {p: run_policy(p, test, e, params, tau) for p in POLICIES}
                    row = {"e": e, "w_irr": w_irr, "c_q": c_q, "alpha": alpha, "tau": tau}
                    for p in POLICIES:
                        row[f"cost_{p}"] = r4(metrics(out[p])["total_cost"])
                    row["q100_proposed"] = r4(metrics(out["proposed"])["questions_per_100"])
                    row["q100_threshold"] = r4(metrics(out["threshold"])["questions_per_100"])
                    mean, lo, hi = paired_bootstrap([o["cost"] for o in out["proposed"]],
                                                    [o["cost"] for o in out["threshold"]],
                                                    C.N_BOOTSTRAP_GRID, C.SEED_BOOTSTRAP)
                    row.update({"mean_cost_diff_vs_threshold": r4(mean),
                                "ci95_low": r4(lo), "ci95_high": r4(hi)})
                    rows.append(row)
    write_csv("sensitivity.csv", rows)


def tradeoff(commands):
    """Points for the trade-off figure: threshold over all tau, proposed over a sweep of c_q."""
    test = [c for c in commands if c["split"] == "test"]
    e, params = C.FIGURE_E, C.DEFAULTS
    rows = []

    def add(policy, setting, out):
        m = metrics(out)
        rows.append({"policy": policy, "setting": setting,
                     "questions_per_100": r4(m["questions_per_100"]),
                     "irreversible_errors_per_100": r4(100 * m["irreversible_error_rate"]),
                     "reversible_errors_per_100": r4(100 * m["reversible_error_rate"]),
                     "total_cost": r4(m["total_cost"])})

    add("always_act", "", run_policy("always_act", test, e, params))
    add("always_ask", "", run_policy("always_ask", test, e, params))
    for tau in C.TAU_GRID:
        add("threshold", f"tau={tau}", run_policy("threshold", test, e, params, tau))
    for c_q in C.FIGURE_CQ_SWEEP:
        add("proposed", f"c_q={c_q}", run_policy("proposed", test, e, dict(params, c_q=c_q)))
    write_csv("tradeoff.csv", rows)


def main():
    os.makedirs(RESULTS, exist_ok=True)
    boards, commands = benchmark.build()
    with open(os.path.join(RESULTS, "benchmark.json"), "w") as f:
        json.dump({"boards": boards, "commands": commands}, f, indent=1)
    summarize_benchmark(boards, commands)
    main_experiment(commands)
    sensitivity(commands)
    tradeoff(commands)
    with open(os.path.join(RESULTS, "run_info.json"), "w") as f:
        json.dump({"python": platform.python_version(),
                   "seeds": {"benchmark": C.SEED_BENCHMARK, "user": C.SEED_USER,
                             "bootstrap": C.SEED_BOOTSTRAP}}, f, indent=1)
    try:
        import make_figure
        make_figure.main()
    except ImportError:
        print("matplotlib not found: figure skipped (use simulation/.venv/bin/python)")
    print(open(os.path.join(RESULTS, "main_results.md")).read())
    print(f"All results written to {RESULTS}")


if __name__ == "__main__":
    main()

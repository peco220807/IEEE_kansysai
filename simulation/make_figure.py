"""Draw the trade-off figure from results/tradeoff.csv.

Run after run_all.py:  simulation/.venv/bin/python simulation/make_figure.py
Panel (a): irreversible errors vs questions. Panel (b): reversible errors vs questions.
Both panels are needed: a policy can look good on (a) only by accepting more errors on (b).
"""

import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import config as C  # noqa: E402

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def main():
    rows = list(csv.DictReader(open(os.path.join(RESULTS, "tradeoff.csv"))))
    for r in rows:
        for k in ["questions_per_100", "irreversible_errors_per_100", "reversible_errors_per_100"]:
            r[k] = float(r[k])

    plt.rcParams.update({"font.size": 8, "font.family": "serif"})
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), sharex=True)
    panels = [("irreversible_errors_per_100", "(a) Irreversible errors / 100 commands"),
              ("reversible_errors_per_100", "(b) Reversible errors / 100 commands")]
    for ax, (y, title) in zip(axes, panels):
        thr = sorted((r for r in rows if r["policy"] == "threshold"), key=lambda r: r["questions_per_100"])
        prop = sorted((r for r in rows if r["policy"] == "proposed"), key=lambda r: r["questions_per_100"])
        ax.plot([r["questions_per_100"] for r in thr], [r[y] for r in thr],
                "-", color="0.55", label=r"Threshold (all $\tau$)")
        ax.plot([r["questions_per_100"] for r in prop], [r[y] for r in prop],
                "o-", color="black", markersize=3, label=r"Reversibility-aware (varying $c_q$)")
        default = next(r for r in prop if r["setting"] == f"c_q={C.DEFAULTS['c_q']}")
        ax.plot(default["questions_per_100"], default[y], "*", color="black", markersize=10,
                label=rf"Reversibility-aware, $c_q$={C.DEFAULTS['c_q']}")
        for name, marker in [("always_act", "s"), ("always_ask", "^")]:
            r = next(r for r in rows if r["policy"] == name)
            ax.plot(r["questions_per_100"], r[y], marker, color="black", fillstyle="none",
                    markersize=6, label=name.replace("_", "-").capitalize())
        ax.set_title(title)
        ax.set_xlabel("Questions per 100 commands")
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=6.5, loc="upper right")
    fig.tight_layout()
    for ext in ["pdf", "png"]:
        fig.savefig(os.path.join(RESULTS, f"tradeoff.{ext}"), dpi=300)
    print("Saved results/tradeoff.pdf and results/tradeoff.png")


if __name__ == "__main__":
    main()

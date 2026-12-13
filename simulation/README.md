# Simulation for Section 5–6

Rebuilds the benchmark, runs the four policies and writes every table and figure to `results/`.

## How to run

```
python3 -m venv simulation/.venv                  # once
simulation/.venv/bin/pip install matplotlib       # once, only needed for the figure
simulation/.venv/bin/python simulation/run_all.py # rebuilds everything (about 15 s)
python3 -m unittest discover simulation           # sanity tests
```

`python3 simulation/run_all.py` also works without matplotlib; it then skips the figure.
The run is deterministic: two runs give byte-identical result files.

## Files

| File | What it does |
|---|---|
| `config.py` | Every constant: seeds, sizes, vocabulary, matcher weights, cost defaults, grids |
| `benchmark.py` | Generates the 30 boards and 200 commands, and pre-draws the simulated user's answers |
| `matcher.py` | Command templates, parser, rule-based candidate scoring and softmax |
| `policies.py` | Equations (1)–(3), the four policies, and the session simulation |
| `evaluate.py` | Metrics, choice of τ on dev, paired bootstrap |
| `run_all.py` | Runs everything and writes `results/` |
| `make_figure.py` | Trade-off figure from `results/tradeoff.csv` |
| `test_simulation.py` | Checks: the Section 4 worked example, parser, split sizes, determinism |

## Outputs (`results/`)

| File | Content |
|---|---|
| `benchmark.json` | All boards and commands, with gold card, candidates, probabilities and user draws |
| `benchmark_summary.csv`, `actions.csv` | Descriptive statistics per split |
| `calibration.csv` | p_max against how often the top candidate is really the gold card |
| `main_results.csv`, `main_results.md` | Four policies on the test split, default weights, each e |
| `bootstrap.csv` | Paired bootstrap 95% CIs, proposed minus each baseline (10,000 resamples) |
| `sensitivity.csv` | Full grid w_irr × c_q × α × e, with CI of proposed minus threshold (2,000 resamples) |
| `tradeoff.csv`, `tradeoff.pdf/png` | Errors vs questions for every τ and for a sweep of c_q |

## Design decisions not fixed by the paper text

These choices are needed to run the experiment. Section 5 should state the ones that matter.

1. **Sessions.** One board = one session. Commands on a board are processed in order and k
   (questions already asked) restarts at 0 on each board. Each policy has its own k.
2. **Dev/test split by board**: 8 boards hold the 50 dev commands, 22 boards the 150 test
   commands, so no board appears in both.
3. **Candidate set.** A card is a candidate if at least one reference word matches a word of its
   title, exactly or with one typo (edit distance 1, words of 4+ letters). The softmax runs over
   candidates only. Every benchmark command has at least 2 candidates and the gold card among
   them (assumption 1 of Section 3), so always-ask asks on every command.
4. **Score** = 2.0 × matched words + 1.5 × (column named and matches) + 1.5 × (person named and
   matches) + 1.0 × recency, softmax temperature 1. These weights were set before the first run
   and were not tuned on any split.
5. **Only the card reference is uncertain.** The action and its target ("to done", "to Dana")
   are parsed by the templates and assumed correct.
6. **Commands.** Action drawn uniformly from the five actions (about 40% irreversible). The
   gold card is one of the 10 most recently touched cards in half of the commands, otherwise
   any card. The reference uses 1 or 2 of the 3 title words; about 25% get a typo, 25% name the
   assignee ("dana's login bug") and 25% name the column ("login bug in review").
7. **τ** is chosen separately for each (e, weights) setting as the value in {0.00, 0.01, …, 1.00}
   with the lowest total weighted cost on dev; ties go to the smaller τ.
8. **Simulated user.** Each command has one pre-drawn number u and one pre-drawn wrong
   candidate. The answer is right when u ≥ e. All policies and all values of e share these
   draws, which makes the comparisons paired.
9. **Costs used for evaluation** are the same weights the proposed policy uses. Cost of a
   command = c_q(k) if a question was asked, plus w(r) if the final card is wrong.
10. **Error rates** are per command over all commands, so irreversible + reversible = total.
11. **Bootstrap** resamples test commands with replacement (percentile 95% CI). It ignores the
    session structure.

## Differences from the current Section 5 text

- The text says boards contain **dependencies** and an **action history**. The code has no
  dependencies; the history is reduced to a recency order of cards. Either drop "dependencies"
  from the text or add them, but they would not affect any result.
- The text says scores are normalized "with a softmax"; it should also say over which cards
  (decision 3).
- The text does not say what a session is (decision 1) or how τ is chosen (decision 7).

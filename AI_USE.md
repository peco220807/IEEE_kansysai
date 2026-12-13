# AI use log

AITU requires disclosure of AI tools: tool, purpose, date, and how the output was checked.

| Date | Who | Tool | Purpose | How it was checked |
|---|---|---|---|---|
| 2026-12-13 | Akbope Bakytkeldy | Claude Code (Anthropic, Claude Opus 5.5) | Drafted the simulation code in `simulation/` (benchmark generator, matcher, policies, evaluation, figure) from the design fixed in Section 5 | Unit tests incl. the Section 4 worked example; rebuilt twice with identical outputs; *to do: Akbope reads every file and confirms every line can be explained* |
| 2026-12-13 | Akbope Bakytkeldy | Claude Code (Anthropic, Claude Opus 5.5) | Revised Abstract, Discussion and Conclusion to the Section VI results; corrected `simulation/README.md`; ran an exploratory rerun with 1,000 test commands (not in the paper) | Every number checked against `simulation/results/`; unit tests pass; *to do: Akbope reads the revised text and confirms it* |

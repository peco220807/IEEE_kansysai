# A Cost-Aware Clarify-or-Act Policy for Resolving Card References in Kanban Board Commands

**Symbat Saparbay**, School of Software Engineering, Astana IT University, Astana, Kazakhstan, 240806@astanait.edu.kz

**Akbope Bakytkeldy**, School of Software Engineering, Astana IT University, Astana, Kazakhstan, 242170@astanait.edu.kz

---

**Abstract**—Voice and text commands can make Kanban board management faster, but short commands such as “move the task to review” often match several cards, and an assistant that guesses wrongly may change the wrong item. This paper studies when a board assistant should ask a clarifying question and when it should act on its most likely interpretation. We model this choice as an expected-cost decision in which the cost of an error depends on whether the resulting board change can be undone, and the cost of asking grows as the user answers more questions in one session. We compare always-act, always-ask, and confidence-threshold policies with the proposed policy on a labeled set of ambiguous commands over simulated boards, using a simulated user with controlled error rates. The reported measures are irreversible errors, reversible errors, the number of clarifying questions, and total weighted cost. [Results to be inserted.] The study uses a rule-based candidate generator and a simulated user, so it does not measure real user behavior.

> **[ЗАМЕТКА:** В аннотации замените «[Results to be inserted.]» на 1–2 предложения с ключевыми цифрами после эксперимента. Пока цифр нет, не добавляйте их выдуманными.**]**

**Keywords**—Kanban; task management; clarification; decision under uncertainty; expected cost; conversational assistants

---

## Introduction

Kanban boards are widely used to track work, and voice and text interfaces lower the effort of updating them during meetings or while away from the screen. Natural-language commands raise a referent problem, however. A command such as “assign it to Aidar” or “move the bug to done” may match several cards once the board contains similar titles, columns, or assignees. An assistant that resolves the reference silently can modify a card the user did not mean, and a wrong change is harmless only when it is easy to revert.

Recent work treats clarify-or-act as a trade-off between the expected benefit of a question and the cost of acting under uncertainty. Studies of human communication show that people ask more when acting incorrectly is costly [1], and decision-theoretic models of assistive agents weigh the value of information against the cost of asking [2]. In embodied settings, ASK-TO-ACT and related frameworks learn when to ask before fetching an object [3]. These works usually assume a uniform cost for errors. On a board, that assumption does not hold: moving a card to a later column can be undone in one step, whereas deleting a card, or reassigning one that carries history and dependencies, cannot.

The system we study follows a propose-and-confirm flow. A command is parsed into one or more proposed actions, the user reviews them, and only confirmed actions are saved to the board. The clarify-or-act decision comes before the proposal step: it determines whether the reference is resolved automatically or whether the user is asked to identify the card before any proposal is shown.

This paper makes three contributions. First, we formulate the clarify-or-act decision for card references with an error cost that depends on the reversibility of the proposed action and a cost of asking that grows with fatigue. Second, we compare four policies on a labeled benchmark of ambiguous commands with a simulated user. Third, we report a sensitivity analysis over the cost weights, which are assumptions and cannot be fixed from first principles. The remainder of the paper reviews related work, defines the problem, describes the policies, reports the setup and results, and discusses limitations.

> **[ЗАМЕТКА:** Вклад (третий пункт и первый) должен совпадать с тем, что реально получилось в эксперименте. Если усталость не войдёт в итоговые результаты, уберите её упоминание здесь.**]**

## Related Work

*Clarification as decision-making.* Tsvilodub et al. show that human clarification requests track both uncertainty about the speaker’s goal and the cost of acting without more information [1]. Nguyen-Hien et al. propose REVOIR (Rational Enquiry via Value-of-Information Reasoning), which asks a question only when its expected improvement in task reward justifies the cost, and achieves comparable success with fewer questions [2]. Both studies use task reward or regret as the criterion. Neither models the reversibility of actions in a structured application state, such as a task board.

*Clarification for assistants and robots.* ASK-TO-ACT [3] and proactive-asking frameworks for continual task assistance [4] train agents to ask targeted questions before acting. Their evaluation domains are household tasks and multimodal settings, and their utility metrics trade accuracy against question frequency. They do not separate errors by whether they can be undone.

*Trust in LLM agent actions.* He et al. report that users readily trust plans and predicted actions that look plausible even when they are wrong, and that involvement in execution does not reliably improve trust calibration [5]. This motivates a policy that decides when confirmation is needed, rather than asking for confirmation on every action. Amershi et al. recommend supporting efficient invocation and dismissal of AI actions and making their consequences clear [6]. Our work turns that guidance into a decision rule for ambiguous references.

*Mixed initiative, clarifying questions, and task boards.* Horvitz argued that an interface agent should weigh the costs and benefits of automated action under uncertainty about the user’s goals, and should use dialog to resolve key uncertainties before acting [7]. In conversational search, Aliannejadi et al. showed that asking clarifying questions improves retrieval for ambiguous queries [8]. Luger and Sellen found a wide gap between what users expect from conversational agents and how these agents actually behave [9], which supports making the assistant’s decisions explicit. Kanban is widely studied in software engineering, and a systematic mapping study summarizes the benefits and challenges reported for its use in software teams [10].

*Reversibility, reliance, and asking for help.* Abowd and Dix treat undo as a user intention that the system should support, not only as a system command [11]; this is the property our cost model uses to separate reversible from irreversible changes. Appropriate reliance on automation depends on trust that is calibrated to the automation’s capability [12], and both overreliance (misuse) and underuse (disuse) of automation are documented failure modes [13]. In collaborative control, a robot asks the human questions when it needs help with cognition or perception [14], an early example of an agent that decides when to ask instead of acting alone.

*Ambiguity, voice assistants, and Kanban practice.* Surveys of conversational search review techniques for handling ambiguous queries, including asking clarifying questions [15], [16]. Field studies of voice assistants show how their use is embedded in everyday social settings [17] and that users meet frequent obstacles, of which natural-language processing errors are the most common [18]. Empirical comparisons of Kanban and Scrum report that lead time almost halved after a company moved from Scrum to Kanban [19] and suggest that Kanban can be better at managing project schedules [20].

To our knowledge, no study combines a reversibility-aware error cost with clarify-or-act decisions for references to cards on a Kanban board. We state this gap with caution, since our literature search was not exhaustive.

> **[ЗАМЕТКА:** Ссылки [1]–[6] проверены и дополнены 13.12.2026 (открытый пункт — площадка [1], см. заметку к References). Раздел расширен до 20 источников по шаблону: [7]–[20] добавлены и проверены по Crossref и репозиториям.**]**

## Problem Formulation

Let B denote a board state, consisting of columns, cards with titles and fields, assignees, and an action history, and let x be a user command. Parsing x against B yields a set of candidate cards C(x) = {c_1, …, c_n} and a candidate action a with type r ∈ {reversible, irreversible}. We estimate a distribution p_i = P(c_i | x, B) over candidates, with p_max = max_i p_i. The assistant chooses among three options: act on the most probable candidate, ask a clarifying question, or show the candidates for selection. In this paper we restrict the choice to act and ask.

Errors are weighted by reversibility. Let w_rev and w_irr be the costs of a wrong reversible and a wrong irreversible change, with w_irr > w_rev, and let c_q be the base cost of asking, which covers user time and friction. Let e be the probability that the simulated user answers a clarifying question incorrectly. The expected losses of the two options are:

E_act = (1 − p_max) · w(r)  (1)

E_ask = c_q(k) + e · w(r)  (2)

c_q(k) = c_q · (1 + α · k)  (3)

where k is the number of questions already asked in the session, α sets how quickly the cost of asking grows with fatigue, and w(r) equals w_rev or w_irr according to the reversibility of the action. The assistant asks when E_ask < E_act. Because E_ask − E_act depends on w(r), an irreversible action makes asking more attractive at the same confidence level, while a reversible one tolerates more uncertainty. With α = 0, the cost of asking is constant and the rule reduces to the version without fatigue.

> **[ЗАМЕТКА:** Проверено 13.12.2026: α и k определены сразу после формулы (3); α = 0.2 совпадает со значением в разделе V. Если меняете значения в разделе V, проверьте снова.**]**

The model rests on three assumptions, which we state explicitly:

(1) The user intends exactly one card, and the candidate set contains that card.

(2) A clarifying answer identifies the intended card with probability 1 − e, independent of the command.

(3) The costs w_rev, w_irr, c_q, and α are fixed for each deployment and do not depend on the candidate.

The first assumption excludes commands that refer to several cards at once, which are treated separately in future work.

## Policies

We compare four policies. Always-act selects the highest-probability candidate. Always-ask asks whenever more than one candidate has nonzero probability. Threshold asks when p_max falls below a value τ, chosen on a development split. The proposed policy applies the decision rule above with w_rev, w_irr, c_q, and α set as described in the experimental setup. Ties and single-candidate cases are resolved by acting, so no policy asks when the reference is unambiguous.

### Worked Example

To illustrate the rule, consider two commands with the same two candidates, p_1 = 0.7 and p_2 = 0.3, with e = 0.05 and k = 0. For “move the review task to done”, the action is reversible, so w(r) = w_rev = 1. Equation (1) gives E_act = 0.3 and Equation (2) gives E_ask = 1.5 + 0.05 = 1.55, so the assistant acts. For “delete the login task”, the action is irreversible, so w(r) = w_irr = 10. Now E_act = 3.0 and E_ask = 2.0, so the assistant asks. The probabilities are the same in both cases, and only the reversibility of the action changes the decision. These numbers are illustrative and are not experimental results.

> **[ЗАМЕТКА:** Пример с k = 0. Числа пересчитаны 13.12.2026 при c_q = 1.5, e = 0.05 и сходятся (0.3 / 1.55 и 3.0 / 2.0). Если меняете α или c_q по умолчанию, пересчитайте цифры здесь.**]**

### Policies Compared

| **Policy**          | **Decision rule**      | **Asks when**          |
|---------------------|------------------------|------------------------|
| Always-act          | Act on top candidate   | Never                  |
| Always-ask          | Ask if ambiguous       | Two or more candidates |
| Threshold           | Ask if p_max below τ   | p_max < τ              |
| Reversibility-aware | Ask if E_ask < E_act   | Eqs. (1)–(3)           |

## Experimental Setup

*Benchmark.* We plan a benchmark of 200 ambiguous commands over 30 simulated boards with 20 to 60 cards each. Commands are generated from templates with paraphrases and typical typos, and each command is labeled with its gold card and with the reversibility of the implied action. Fifty commands form the development split used to choose τ, and 150 form the test split.

Each board contains columns, cards with identifiers, titles, assignees, due dates, and dependencies, and an action history. The action vocabulary has five operations:

- move a card between columns (reversible);
- change the assignee (reversible);
- edit a field such as the due date (reversible);
- archive a card (irreversible without a backup);
- delete a card (irreversible).

*Candidate generation.* Candidates are produced by a rule-based matcher that scores cards by title token overlap, column, assignee, and recency. Scores are normalized with a softmax to give the probabilities p_i. This keeps the experiment independent of a language model, so the results apply to this generator. Replacing it with an LLM parser is left for future work.

*Simulated user.* When the assistant asks, the simulated user selects the gold card with probability 1 − e, and a random other candidate otherwise. We set e to 0, 0.05, and 0.10. Default cost weights are w_rev = 1, w_irr = 10, c_q = 1.5, and α = 0.2. A sensitivity grid varies w_irr over {3, 10, 30}, c_q over {0.5, 1.5, 3}, and α over {0, 0.2, 0.5}.

> **[ЗАМЕТКА:** Значения по умолчанию (w_irr = 10, c_q = 1.5, α = 0.2) и сетки — это предположения. Перед запуском решите, фиксируете ли их до эксперимента.**]**

*Reproducibility.* Board generators, command templates, and random seeds will be released with the paper, so each comparison can be rerun. All policies use the same candidate probabilities, so differences come from the decision rule alone.

*Metrics.* We report the rate of irreversible errors, the rate of reversible errors, the mean number of clarifying questions per command, the number of questions per 100 commands, and the total weighted cost. Differences between policies are assessed with paired bootstrap confidence intervals over commands.

## Results

[Results to be inserted after experiments. Planned content: a table comparing the four policies on the test split for each value of e, a sensitivity analysis over w_irr, c_q, and α, and a figure showing the trade-off between irreversible errors and questions asked per 100 commands.]

> **[ЗАМЕТКА:** Этот раздел полностью пустой. Заполните после эксперимента. Если результатов не будет, статью лучше не подавать на этот дедлайн.**]**

## Discussion and Limitations

The main claim depends on the assumption that irreversible errors are much costlier than reversible ones. If users do not value that difference, the reversibility-aware policy reduces to a threshold policy and offers no gain. The sensitivity analysis shows where the advantage holds and where it disappears.

The study has four limitations. The candidate generator is rule-based, so its probabilities may be less well calibrated than those of a language model. The simulated user does not capture hesitation, a change of mind, or the cost of reading a question. The boards are synthetic and smaller than many production boards. Finally, the cost weights are set by the authors and are not derived from user data.

User fatigue is modeled through the parameter α and is not measured. Whether repeated questions actually reduce willingness to keep using the assistant can only be tested with real users, for example through a short survey after a session.

> **[ЗАМЕТКА:** Ограничения пересмотрите после результатов. Если α окажется неважным, это тоже нужно написать.**]**

Threats to validity fall into three groups. For internal validity, the simulated user and the candidate generator are under our control, so the comparison measures the decision rule rather than the generator’s accuracy. For external validity, synthetic boards and template commands may understate the variety of real phrasing and the size of real projects. For construct validity, the weights assign a numerical value to a wrong change, and another team could reasonably choose different values. The sensitivity analysis addresses this last concern directly.

The decision rule also suggests an interface consequence. When the policy asks, the question should name the candidates and the action explicitly, so the answer takes a single tap or word. When it acts on a reversible change, the interface should show an undo control rather than a confirmation dialog. Both choices follow from the cost model and could be tested in a later user study, but they are not evaluated here.

## Conclusion

We framed clarify-or-act for Kanban card references as an expected-cost decision, in which the cost of an error depends on whether the change can be reversed and the cost of asking grows with fatigue. The formulation is simple, requires no language model or interface to evaluate, and yields a testable prediction about when clarification should be used. Future work will replace the rule-based candidate generator with an LLM parser, collect real user data to estimate the cost weights, and extend the policy with a list-selection option.

> **[ЗАМЕТКА:** Заключение перепишите под итоговые результаты, особенно если гипотеза не подтвердилась.**]**

> **[ЗАМЕТКА:** Укажите гранты или поддержку, если они есть. Если нет, раздел можно удалить.**]**

> **[ЗАМЕТКА:** Раздел Acknowledgment удалён, пока нет информации о гранте или поддержке. Если данные появятся, верните раздел перед References.**]**

### References

1. P. Tsvilodub, K. Mulligan, T. Snider, R. D. Hawkins, and M. Franke, “Act or Clarify? Modeling Sensitivity to Uncertainty and Cost in Communication,” arXiv:2602.02843, 2026. [Verify: publication in Proc. Annual Meeting of the Cognitive Science Society (CogSci 2026) could not be confirmed.]
2. T. D. Nguyen-Hien, Y. W. Teh, W. S. Lee, and T. Zhi-Xuan, “Rational Clarification by Assistive Agents via Value-of-Information Reasoning,” arXiv:2609.37588, 2026.
3. R. Ramrakhya, M. Chang, X. Puig, R. Desai, Z. Kira, and R. Mottaghi, “Grounding Multimodal LLMs to Embodied Agents that Ask for Help with Reinforcement Learning,” arXiv:2504.00907, 2025.
4. C. He, S. Li, C. Ma, B. Zou, L. Sun, J. Chen, J. Xing, Y. Shi, and H. Ma, “PACT: Proactive Asking for Continual Task Assistance in Human-Robot Collaboration,” arXiv:2605.24350, 2026.
5. G. He, G. Demartini, and U. Gadiraju, “Plan-Then-Execute: An Empirical Study of User Trust and Team Performance When Using LLM Agents As A Daily Assistant,” in Proc. CHI Conf. Human Factors in Computing Systems (CHI ’25), 2025, Art. no. 414, doi: 10.1145/3706598.3713218.
6. S. Amershi, D. Weld, M. Vorvoreanu, A. Fourney, B. Nushi, P. Collisson, J. Suh, S. Iqbal, P. Bennett, K. Inkpen, J. Teevan, R. Kikin-Gil, and E. Horvitz, “Guidelines for Human-AI Interaction,” in Proc. CHI Conf. Human Factors in Computing Systems (CHI ’19), Glasgow, UK, 2019, doi: 10.1145/3290605.3300233.
7. E. Horvitz, “Principles of Mixed-Initiative User Interfaces,” in Proc. SIGCHI Conf. Human Factors in Computing Systems (CHI ’99), Pittsburgh, PA, USA, 1999, pp. 159–166, doi: 10.1145/302979.303030.
8. M. Aliannejadi, H. Zamani, F. Crestani, and W. B. Croft, “Asking Clarifying Questions in Open-Domain Information-Seeking Conversations,” in Proc. 42nd Int. ACM SIGIR Conf. Research and Development in Information Retrieval (SIGIR ’19), 2019, pp. 475–484, doi: 10.1145/3331184.3331265.
9. E. Luger and A. Sellen, “‘Like Having a Really Bad PA’: The Gulf between User Expectation and Experience of Conversational Agents,” in Proc. CHI Conf. Human Factors in Computing Systems (CHI ’16), San Jose, CA, USA, 2016, pp. 5286–5297, doi: 10.1145/2858036.2858288.
10. M. O. Ahmad, D. Dennehy, K. Conboy, and M. Oivo, “Kanban in software engineering: A systematic mapping study,” J. Syst. Softw., vol. 137, pp. 96–113, Mar. 2018, doi: 10.1016/j.jss.2017.11.045.
11. G. D. Abowd and A. J. Dix, “Giving undo attention,” Interact. Comput., vol. 4, no. 3, pp. 317–342, Dec. 1992, doi: 10.1016/0953-5438(92)90021-7.
12. J. D. Lee and K. A. See, “Trust in automation: Designing for appropriate reliance,” Hum. Factors, vol. 46, no. 1, pp. 50–80, 2004, doi: 10.1518/hfes.46.1.50_30392.
13. R. Parasuraman and V. Riley, “Humans and automation: Use, misuse, disuse, abuse,” Hum. Factors, vol. 39, no. 2, pp. 230–253, 1997, doi: 10.1518/001872097778543886.
14. T. Fong, C. Thorpe, and C. Baur, “Robot, asker of questions,” Robot. Auton. Syst., vol. 42, no. 3–4, pp. 235–243, 2003, doi: 10.1016/S0921-8890(02)00378-0.
15. K. Keyvan and J. X. Huang, “How to approach ambiguous queries in conversational search: A survey of techniques, approaches, tools, and challenges,” ACM Comput. Surv., vol. 55, no. 6, pp. 1–40, 2023, doi: 10.1145/3534965.
16. H. Zamani, J. R. Trippas, J. Dalton, and F. Radlinski, “Conversational information seeking,” Found. Trends Inf. Retr., vol. 17, no. 3–4, pp. 244–456, 2023, doi: 10.1561/1500000081.
17. M. Porcheron, J. E. Fischer, S. Reeves, and S. Sharples, “Voice interfaces in everyday life,” in Proc. CHI Conf. Human Factors in Computing Systems (CHI ’18), Montreal, QC, Canada, 2018, pp. 1–12, doi: 10.1145/3173574.3174214.
18. C. Myers, A. Furqan, J. Nebolsky, K. Caro, and J. Zhu, “Patterns for how users overcome obstacles in voice user interfaces,” in Proc. CHI Conf. Human Factors in Computing Systems (CHI ’18), Montreal, QC, Canada, 2018, pp. 1–7, doi: 10.1145/3173574.3173580.
19. D. I. K. Sjøberg, A. Johnsen, and J. Solberg, “Quantifying the effect of using Kanban versus Scrum: A case study,” IEEE Softw., vol. 29, no. 5, pp. 47–53, 2012, doi: 10.1109/MS.2012.110.
20. H. Lei, F. Ganjeizadeh, P. K. Jayachandran, and P. Ozcan, “A statistical analysis of the effects of Scrum and Kanban on software development projects,” Robot. Comput.-Integr. Manuf., vol. 43, pp. 59–67, Feb. 2017, doi: 10.1016/j.rcim.2015.12.001.

> **[ЗАМЕТКА:** Список литературы содержит 20 записей, как требует шаблон. Запись [1] с пометкой «Verify» нужно сверить с первоисточником до подачи. Индексация в Scopus по данным SCImago (проверено 13.12.2026 через поисковую выдачу, страницы SCImago напрямую не открывались): [6], [7], [9], [17], [18] — CHI Proceedings, Scopus ID 31473, охват 1982–1983, 1986, 1988–2024; [8] — SIGIR 2019, Scopus ID 21100933298; [10] — Journal of Systems and Software, ID 19309; [11] — Interacting with Computers, ID 25547, охват 1989–2026; [12], [13] — Human Factors, ID 29755, охват 1958–2026; [14] — Robotics and Autonomous Systems, ID 18079, охват 1988–2026; [15] — ACM Computing Surveys, ID 23038, охват 1969–2025; [16] — Foundations and Trends in Information Retrieval, ID 5100155071, охват 2006, 2008–2025; [19] — IEEE Software, ID 18709, охват 1984–2026; [20] — Robotics and Computer-Integrated Manufacturing, ID 18080, охват 1984–1994, 1996–2026. Итого 15 из 20 (75%). [5] (CHI 2025) пока не входит в охват SCImago. [1]–[4] — препринты arXiv, в Scopus не индексируются. Индексацию в Web of Science через SCImago проверить нельзя.**]**

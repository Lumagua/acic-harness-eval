# What a check shares with what it checks

Claude Opus 5.5 estimated the average treatment effect on the treated across 231 simulated datasets; the true effects were hidden from it.

* A: the agent worked alone, with one prompt and three independent runs (A1–A3).
* B: a harness added an interview, written specification, prespecified check, and audit; I answered questions and approved decisions.
* C: added a Codex review (`gpt-6-astra`) and reimplementation (`gpt-6.1-terra`) to B.
* C-all: accepted every review finding, with no human decisions within the arm. I had instructed the agent to apply its recommended fix if a check failed.

Claude Code control sessions ran the experiment and presented the review findings to me.

Before the first run, I predicted that B would outperform A and recorded what would count as a clear win: a 95% interval entirely below zero for B’s minus A’s squared error. The interval crossed zero. B’s RMSE was 0.021 against A’s 0.018 (`results/comparisons.csv`). I had assumed that a more controlled process would improve accuracy, without establishing that its checks would correct errors affecting the metric.

I had rejected a `gpt-6-astra` proposal to add stress scenarios to C’s coverage check. C-all included them. All eight original scenarios passed, but two of the three new ones failed. After the prespecified remedy failed, the agent widened the intervals using a constant calculated from the same simulations used by the check; coverage in those conditions rose from 71.9% and 77.1% to 94.8% and 94.4%. My rule allowed the agent to accept the revised intervals without testing them on fresh simulations. Against the truth, C-all covered 98.3% of datasets, suggesting conservative intervals.

`gpt-6.1-terra` reimplemented C’s estimator. Its output matched the agent’s bit for bit on 76 of 77 files. I had accepted a finding that made the specification an executable contract, fixing the seeds, folds, and settings. The comparison could check the implementation, but it could not independently establish that their shared analytical choices were appropriate.

`gpt-6-astra` raised twelve findings on C’s specification. I rejected eight, including three that would have changed the estimator and its intervals, because I wanted C to remain comparable to B. The control session presented those three findings with their costs but not their possible benefits, and I did not ask for those benefits before deciding. I had a reason for keeping C close to B, but I had not weighed it against what the changes might have gained.

A harness can make a process more explicit and repeatable, but checking an implementation, evaluating a specification, and measuring statistical performance answer different questions.

Next time, I would use the agent for initial estimates and test its intervals before relying on them. A1’s accurate point estimates came with 79.7% coverage, while the other two runs covered about 96%. I would evaluate coverage against a prespecified criterion on simulations kept separate from calibration and reviewed for assumptions the agent might have shared. Before rejecting a change to preserve comparability, I would ask what it might improve as well as what it would cost.

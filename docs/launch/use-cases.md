# Five ways to qualify a prompt

The [interactive replay](index.html) and commands below use the same synthetic ticket-routing fixture. Each command runs CPO locally from the repository root. The examples describe practical applications, not production deployments.

## 1. Protect a high-priority support escalation

```sh
python -m benchmarks.qualification_walkthrough --variant broad
```

The new prompt gets eight of nine holdout tickets right, up from five. It misses **Disputed charge**, a protected case the incumbent passed. The decision is `KEEP CURRENT`. For a support deployment, mark critical rows before the experiment, then review the matched losses rather than relying on the average.

## 2. Detect a regression in a smaller queue

```sh
python -m benchmarks.qualification_walkthrough --variant priority
```

The aggregate score increases by two passes, but the Returns family drops from two passes to one. CPO keeps the incumbent. In a multilingual service, assign each language a family so a large improvement in one market cannot hide a decline in another.

## 3. Require a meaningful gain before changing a live prompt

```sh
python -m benchmarks.qualification_walkthrough --variant guarded --minimum-gain 2
python -m benchmarks.qualification_walkthrough --variant guarded --minimum-gain 3
```

The same two extra passes clear the first threshold and miss the second. In real work, choose a threshold in absolute matched passes before inspecting the holdout. This replay explains the threshold. It is not a procedure for tuning it on test data.

## 4. Set an evaluation budget in CI

```sh
python -m benchmarks.qualification_walkthrough --budget 4
python -m benchmarks.qualification_walkthrough --budget 9
```

Four calls cover only the incumbent’s validation rows. At nine calls, one training probe and four challenger evaluations also fit. A separate 18 calls compare both prompts on the nine holdout tickets. Reserve those calls and any model-backed proposal costs separately from the search cap.

## 5. Audit a release decision after a change

```sh
python -m benchmarks.qualification_walkthrough --matrix > decisions.json
python -m unittest discover -s tests -p test_qualification_walkthrough.py
```

The JSON contains all 18 combinations of variant, search cap and gain threshold. The test compares them with the offline snapshot. For a real comparison, retain the prompt revisions, seed, row IDs, protected cases, exact paired outcomes and call counts. Store private evidence outside a public repository.

## Adapt the fixture

Read [the example callbacks](../../benchmarks/qualification_walkthrough.py) and [the public cycle](../../cpo/cycle.py). Supply actual training feedback to a proposer, evaluate candidates on validation rows, then provide an independent boolean qualifier. Replacing the scripted replies changes the evidence. Report that new experiment separately.

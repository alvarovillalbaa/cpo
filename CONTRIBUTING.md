# Contributing to CPO

Start with a small question about prompt selection or qualification. Link a minimal example, deterministic seed and observed result. Use synthetic data when describing an issue.

## Reproduce the behavior

Use a Python 3.10+ virtual environment and a source checkout. These checks cover core search and the offline walkthrough without calling a provider.

```sh
python -m benchmarks.qualification_walkthrough --variant guarded
python -m unittest discover -s tests -p test_cycle.py
python -m unittest discover -s tests -p test_qualification_walkthrough.py
git diff --check
```

For changes affecting the research suite, follow [the test instructions](docs/testing.md) and list the commands and versions you actually ran. A successful replay covers the recorded cases only.

## Design a useful comparison

- Keep train, validation and holdout row IDs disjoint. Never route holdout feedback into the proposer. Qualify new cycles on fresh holdouts.
- Report search calls, proposal costs and holdout calls separately. Compare against a baseline under the same budget, seeds and data.
- Include gains, matched critical losses and changes by family. Document failed thresholds alongside passing results.
- Add a small regression test before changing a public callback or scoring rule. Keep existing research records immutable and publish new results separately.
- Use only authorized data. Omit credentials, private prompts, identifiers and provider journals that could expose user content.

## Updating the replay

The standalone [interactive page](docs/launch/index.html) embeds the JSON emitted by `python -m benchmarks.qualification_walkthrough --matrix` in the script with ID `replay`. Replace only that script’s data after intentional fixture changes. Keep the fixture synthetic and free of markup. Check [the parity test](tests/test_qualification_walkthrough.py), captions, README table and visible explanations together.

## Licenses and data

Original project code and documentation use the [MIT license](LICENSE). Third-party materials retain their own terms and notices. Preserve the [GEPA artifact](benchmarks/data/LICENSE.gepa-artifact), [PromptEval](benchmarks/data/LICENSE.prompteval) and [bounded discovery transfer](benchmarks/data/bounded-discovery-transfer/LICENSE.cdla-permissive-2.0) notices. For new data, document provenance, revision, redistribution terms and any transformation.

## Pull request

Explain the use case, affected public behavior, evidence, limitations and reproduction steps. Separate changes to search policy from fixture refreshes when possible. Distinguish scripted callbacks, recorded replies and new provider evaluations.

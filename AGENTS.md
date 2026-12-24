# ovos-skill-number-facts

An OpenVoiceOS skill that speaks trivia facts and math facts about numbers. It gets the facts from `http://numbersapi.com` and reads the number with `numtag`.

## Map

| Path | What it holds |
| :--- | :--- |
| `__init__.py` | `extract_number`, the four fetch functions, `NumbersSkill` with two intent handlers |
| `locale/<lang>/` | `number_trivia.intent`, `math_trivia.intent`, `no_number_found.dialog`, `random.voc`, `math.voc`, `skill.json` |
| `pyproject.toml` | metadata, dependencies, the `opm.skill` entry point `ovos-skill-number-facts.openvoiceos` |
| `version.py` | the version block that the release workflow writes |
| `test/unittests/` | plugin loading, number extraction, the guards for zero and for no number, `random.voc` |
| `test/end2end/` | intent routing and `golden_utterances_<lang>.jsonl`, `negative_utterances_<lang>.jsonl` |
| `docs/` | the user pages and `check_examples.py` |

The package name is `ovos_skill_number_facts`. It maps to the repository root.

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test/unittests/
.venv/bin/pytest test/end2end/
uvx ruff check .
python3 docs/check_examples.py
```

The CI commands are in these files of `.github/workflows/`:

| Workflow | What it runs |
| :--- | :--- |
| `build-tests.yml` | `test/unittests` with the `test` extra, with the system packages `swig` and `libfann-dev` |
| `coverage.yml` | coverage of `test/unittests/` |
| `ovoscope.yml` | `test/end2end/`, with Adapt required |
| `lint.yml` | `ruff check`, which reports only, and `actionlint` on the workflow files, which fails the job on a finding |
| `skill-check.yml`, `locale_check.yml` | the skill and locale checks of `gh-automations` |

No workflow runs `docs/check_examples.py`. Run it after a change to the code, a locale file or a page.

## Rules that the tests enforce

- Each locale with a `.intent` file has a `golden_utterances_<lang>.jsonl` file.
- A golden row must reach its `intent_label`, and a negative row must reach no intent of the skill. `ovoscope_min_routing_rate` in `pyproject.toml` sets the rate that must go right.
- The handlers treat 0 as a number. A `False` or `None` result means no number.
- A number-fact request in which no number is read speaks `no_number_found` before the random fact.
- A message with a true `random` value in its data speaks only the random fact.
- An article such as "uma" in "uma curiosidade" is not the number 1.

## Other rules

- `skill-check.yml` fails when `en-US` is missing.
- Do not edit `version.py`. The release workflow writes it.
- An end-to-end test that runs a handler replaces the four fetch functions with stubs. Thus the tests send no request to the service.

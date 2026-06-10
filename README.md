# good-tests

A teaching repo: the same ~190-line loan calculator tested two ways.

- `tests_bad/` — **100.0% branch coverage**, catches **0/4** injected bugs.
- `tests_good/` — **80.6% branch coverage**, catches **4/4** injected bugs.

Read **[TESTING_PHILOSOPHY.md](TESTING_PHILOSOPHY.md)** for the full
walkthrough — that's the document to share.

## Layout

```
src/loancalc/          the library (payments, amortization, fees, eligibility, CLI)
tests_bad/             coverage-chasing tests: every branch runs, nothing is verified
tests_good/            behavior tests: exact values, invariants, boundaries, error messages
scripts/mutation_demo.py   injects real bugs and runs both suites against them
```

## Setup

```bash
uv venv && uv pip install pytest pytest-cov
# or: python3 -m venv .venv && .venv/bin/pip install pytest pytest-cov
```

## Run

```bash
make cov-bad         # bad suite + branch coverage report
make cov-good        # good suite + branch coverage report
make mutation-demo   # inject 4 bugs, see which suite notices
```

# Coverage Is Not Quality: A Working Example

This repo exists to demonstrate one idea: **a coverage percentage tells you
what code your tests *executed*, not what behavior your tests *verified*.**
You can hit 100% branch coverage with tests that would let almost any bug
ship. You can also sit at 80% coverage with tests that catch every bug that
matters. This repo contains both suites, running against the same code, so
you can see it for yourself.

The punchline up front, from actual runs in this repo:

| Suite | Branch coverage | Injected bugs caught |
|---|---|---|
| `tests_bad/` | **100.0%** | **0 / 4** |
| `tests_good/` | **80.6%** | **4 / 4** |

One important clarification before anything else: **the lesson is not
"coverage doesn't matter" and it is not "aim for 80%."** Our goal is 100%
branch coverage *with good tests*. The good suite here sits at 80.6% only
because this demo deliberately leaves the presentation code untested to
make the contrast visible. Coverage is the floor, not the goal: a line
that never executed is definitely untested, but a line that executed is
not necessarily tested.

## The codebase

`src/loancalc/` is a small loan math library (~190 lines):

- `monthly_payment` — the standard amortization formula, with a special
  case for zero-rate loans.
- `amortization_schedule` — the month-by-month payment breakdown; the
  final payment absorbs rounding drift.
- `total_interest` — lifetime interest cost.
- `late_fee` — a policy full of boundaries: 10-day grace period, a
  max($15, 5%) fee, a $25 escalation after 30 days.
- `check_eligibility` — underwriting rules: credit floor, 43% DTI cap,
  loan-to-income cap. Returns denial *reasons*, not just a boolean.
- `loan_summary` and `cli.py` — pure presentation. No business logic.

This is the kind of code where test quality is life or death: nearly every
function is arithmetic with boundaries, and a silently-wrong number is far
worse than an exception.

## The bad suite: 100% coverage, zero protection

Open `tests_bad/test_calculator.py` and read it critically. Every branch
in the library executes when it runs — the coverage report is a wall of
100%. Now look at what it actually *claims*:

```python
def test_monthly_payment():
    result = monthly_payment(100_000, 0.06, 360)
    assert result is not None
    assert result > 0
```

This test passes if the payment is $599.55. It also passes if the payment
is $1, or $9 million. The function could return the principal, the term,
or a random number and this test would stay green.

The failure patterns to learn to recognize:

1. **Existence assertions.** `assert result is not None`,
   `assert result > 0`, `assert isinstance(x, list)`. These verify the
   *type* of the answer, never the answer.
2. **`pytest.raises(Exception)`.** Too broad. A `TypeError` from a real
   bug satisfies it just as well as the intended `LoanError`. And nothing
   checks *which* validation fired — pass a negative principal and a
   negative rate, and you'll never know the code only rejected one of them.
3. **Counting instead of checking.** `assert len(schedule) == 60` is
   true of any 60-element list, including one where every payment is wrong.
4. **Running code without looking at output.** The CLI test calls
   `main()` through every branch and never reads a line it printed. The
   coverage tool is delighted. Nothing was tested.
5. **One test per function, named after the function.** `test_late_fee`
   tells you nothing when it fails. Compare with
   `test_day_10_is_the_last_day_of_grace` — the name *is* the spec.

Nobody writes this suite on purpose. It's what you get when the metric
becomes the goal: someone is told "get this file to 100%," writes tests
until the report says 100%, and stops. The metric was satisfied; the
purpose of the metric was not.

## The good suite: every assertion pins a behavior

`tests_good/` is organized by behavior, not by function — one file per
policy area (`test_payments.py`, `test_late_fee.py`, `test_eligibility.py`),
classes grouping related behaviors, names that read as specifications.

What makes these tests strong:

1. **Exact known values.** `monthly_payment(100_000, 0.06, 360) == 599.55`
   is a textbook mortgage figure you can verify with any financial
   calculator. If anyone touches the formula — changes `/12` to `/10`,
   swaps an exponent — this fails immediately and the diff tells you the
   correct answer.
2. **Properties that must hold.** The schedule's principal parts must sum
   to exactly the loan amount; the final balance must be exactly zero;
   every row must split exactly into principal + interest; interest must
   decrease monotonically. These are *invariants* — they catch whole
   classes of bugs without needing a precomputed value for every row.
3. **Both sides of every boundary.** Day 10 → $0.00, day 11 → $25.00.
   Day 30 → $15.00, day 31 → $40.00. Credit score 640 passes, 600 gets
   a reason. Off-by-one bugs live on boundaries; a test only on one side
   can't see them.
4. **Specific exceptions with messages.**
   `pytest.raises(LoanError, match="principal must be positive")` verifies
   the right rule rejected the right input — not merely that something blew up.
5. **The reasons, not just the boolean.** Eligibility tests assert the
   exact denial reasons a customer would see, including the case where
   *two* rules fail and both reasons must appear. The denial reason is
   the product; test the product.
6. **Deliberate omissions.** `loan_summary` and `cli.py` are untested
   here — that's the 19.4% gap. They contain zero business logic; a bug
   there misformats a string. That tradeoff was made *consciously and
   visibly*, which is very different from coverage that's missing because
   nobody thought about it. (In a real repo, we'd close this gap too —
   cheaply, with a couple of output-snapshot tests — and be at 100% with
   good tests. That is always the target.)

## The proof: mutation testing

Talk is cheap, so `scripts/mutation_demo.py` settles it empirically. It
copies the source, injects one realistic bug at a time, and runs both
suites against the broken code:

| Injected bug | tests_bad (100%) | tests_good |
|---|---|---|
| Interest computed at rate/10 instead of rate/12 | passed — shipped | **caught** |
| Grace period typo: 10 days → 100 days | passed — shipped | **caught** |
| DTI cap typo: 0.43 → 4.3 | passed — shipped | **caught** |
| Credit check inverted: `< 640` → `> 640` | passed — shipped | **caught** |

Run it yourself: `make mutation-demo`.

Think about what each of those bugs means at a lender: every loan
mispriced by 20%, late fees never collected, ineligible applicants
approved, *qualified* applicants denied. The 100%-coverage suite shipped
all four. This is the technique behind real mutation-testing tools
(`mutmut`, `cosmic-ray`) — if you ever want to audit a suite's actual
strength, mutation score is the honest metric that coverage pretends to be.

## The philosophy, in five rules

1. **Write the assertion first.** Before writing a test, ask: "what exact
   value or property am I claiming?" If the answer is "that it doesn't
   crash," you haven't found the test yet.
2. **A test you couldn't fail is not a test.** For every test, imagine a
   plausible bug — wrong constant, flipped comparison, off-by-one — and
   check the test would go red. (That's all mutation testing does,
   automatically.)
3. **Test boundaries on both sides.** Wherever the code says `<`, `<=`,
   or a magic number, there are two test cases, one on each side.
4. **Coverage is a floor, not a goal.** Use the coverage report to find
   code you *forgot* to test. Never write a test whose purpose is to move
   the number. 100% branch coverage is the target — earned with
   assertions, not gamed with execution.
5. **Tests are the spec.** A reader should be able to reconstruct the
   late-fee policy from `test_late_fee.py` without opening the source.
   Name tests after behaviors, group them by policy, and assert what the
   user of the code would actually see.

## Try it

```bash
uv venv && uv pip install pytest pytest-cov   # or: pip install pytest pytest-cov

make cov-bad         # 100.0% coverage, 11 hollow tests
make cov-good        # 80.6% coverage, 36 real tests
make mutation-demo   # the part that settles the argument
```

Then do the exercise that makes it stick: pick any line of business logic
in `calculator.py`, break it on purpose, and run both suites. If
`tests_good` ever stays green for a bug that matters, that's not a win —
it's the next test to write.

"""Tiny CLI wrapper. Presentation only — parses args, prints, exits.

There is no business logic here, which is why the good suite leaves it
untested: a bug in this file misprints a table; a bug in calculator.py
miscalculates a loan.
"""

import sys

from loancalc.calculator import amortization_schedule, loan_summary


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    show_schedule = "--schedule" in args
    args = [a for a in args if a != "--schedule"]

    if len(args) != 3:
        print("usage: loancalc PRINCIPAL ANNUAL_RATE TERM_MONTHS [--schedule]")
        return 1

    principal, rate, term = float(args[0]), float(args[1]), int(args[2])
    print(loan_summary(principal, rate, term))

    if show_schedule:
        print("  # |    Payment |  Principal |   Interest |      Balance")
        for row in amortization_schedule(principal, rate, term):
            print(
                f"{row.number:>3} | {row.amount:>10,.2f} | {row.principal:>10,.2f}"
                f" | {row.interest:>10,.2f} | {row.balance:>12,.2f}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

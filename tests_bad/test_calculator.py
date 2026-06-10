"""The BAD suite.

Every branch in loancalc executes when this file runs — coverage reports
100%. But look at what the assertions actually claim: almost nothing.
These tests check that the code *runs*, not that it is *correct*. If the
interest formula were wrong, every test here would still pass.
"""

import pytest

from loancalc import (
    amortization_schedule,
    check_eligibility,
    late_fee,
    loan_summary,
    monthly_payment,
    total_interest,
)


def test_monthly_payment():
    result = monthly_payment(100_000, 0.06, 360)
    assert result is not None
    assert result > 0


def test_monthly_payment_zero_rate():
    result = monthly_payment(12_000, 0, 24)
    assert result > 0


def test_monthly_payment_errors():
    # Hits all four validation branches. But `Exception` is so broad that
    # a TypeError from a real bug would also pass, and nothing checks
    # *which* input was rejected or what the message says.
    with pytest.raises(Exception):
        monthly_payment(-1, 0.06, 360)
    with pytest.raises(Exception):
        monthly_payment(100_000, -0.01, 360)
    with pytest.raises(Exception):
        monthly_payment(100_000, 6, 360)
    with pytest.raises(Exception):
        monthly_payment(100_000, 0.06, 0)


def test_amortization_schedule():
    schedule = amortization_schedule(50_000, 0.05, 60)
    assert isinstance(schedule, list)
    assert len(schedule) == 60


def test_total_interest():
    assert total_interest(50_000, 0.05, 60) > 0


def test_late_fee():
    assert late_fee(500, 0) >= 0
    assert late_fee(500, 5) >= 0
    assert late_fee(500, 15) >= 0
    assert late_fee(500, 45) >= 0
    assert late_fee(100, 15) >= 0


def test_late_fee_errors():
    with pytest.raises(Exception):
        late_fee(0, 5)
    with pytest.raises(Exception):
        late_fee(500, -1)


def test_check_eligibility():
    result = check_eligibility(720, 90_000, 50_000, 500)
    assert isinstance(result, tuple)

    result = check_eligibility(600, 30_000, 200_000, 2_000)
    assert isinstance(result, tuple)
    assert result[1] is not None


def test_check_eligibility_errors():
    with pytest.raises(Exception):
        check_eligibility(900, 90_000, 50_000, 500)
    with pytest.raises(Exception):
        check_eligibility(720, 0, 50_000, 500)
    with pytest.raises(Exception):
        check_eligibility(720, 90_000, 50_000, -1)


def test_loan_summary():
    assert "loan" in loan_summary(100_000, 0.06, 360)
    assert "loan" in loan_summary(12_000, 0, 24)


def test_cli():
    # Classic coverage chasing: run the CLI through every branch and
    # never look at a single line it printed.
    from loancalc.cli import main

    assert main(["100000", "0.06", "360"]) == 0
    assert main(["100000", "0.06", "360", "--schedule"]) == 0
    assert main(["oops"]) == 1

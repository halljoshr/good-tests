"""The GOOD suite — payment math.

Every assertion here pins the code to a value or property you could
verify by hand (or against a financial calculator). If the formula
changes in any way, something in this file fails and tells you why.
"""

import pytest

from loancalc import (
    LoanError,
    amortization_schedule,
    monthly_payment,
    total_interest,
)


class TestMonthlyPayment:
    def test_standard_30_year_mortgage(self):
        # $100k at 6% for 30 years is a textbook case: $599.55/month.
        assert monthly_payment(100_000, 0.06, 360) == 599.55

    def test_five_year_auto_loan(self):
        # Cross-checked against an amortization table.
        assert monthly_payment(20_000, 0.05, 60) == 377.42

    def test_zero_rate_divides_principal_evenly(self):
        assert monthly_payment(12_000, 0, 24) == 500.00

    def test_single_month_term_pays_principal_plus_one_month_interest(self):
        # 12% APR == 1%/month, so $1,000 for 1 month costs $1,010.
        assert monthly_payment(1_000, 0.12, 1) == 1_010.00

    @pytest.mark.parametrize(
        ("principal", "rate", "term", "message"),
        [
            (-1, 0.06, 360, "principal must be positive"),
            (0, 0.06, 360, "principal must be positive"),
            (100_000, -0.01, 360, "cannot be negative"),
            (100_000, 6, 360, "must be a decimal"),
            (100_000, 0.06, 0, "at least 1 month"),
        ],
    )
    def test_invalid_inputs_raise_loan_error(self, principal, rate, term, message):
        with pytest.raises(LoanError, match=message):
            monthly_payment(principal, rate, term)


class TestAmortizationSchedule:
    @pytest.fixture
    def schedule(self):
        return amortization_schedule(20_000, 0.05, 60)

    def test_principal_parts_sum_to_exactly_the_loan_amount(self, schedule):
        assert round(sum(p.principal for p in schedule), 2) == 20_000.00

    def test_final_balance_is_zero(self, schedule):
        assert schedule[-1].balance == 0.00

    def test_every_payment_splits_exactly_into_principal_and_interest(self, schedule):
        for row in schedule:
            assert row.amount == round(row.principal + row.interest, 2)

    def test_first_month_interest_is_one_month_at_the_annual_rate(self, schedule):
        assert schedule[0].interest == round(20_000 * 0.05 / 12, 2)

    def test_interest_decreases_as_the_balance_falls(self, schedule):
        interests = [p.interest for p in schedule]
        assert interests == sorted(interests, reverse=True)

    def test_schedule_has_one_row_per_month(self, schedule):
        assert len(schedule) == 60
        assert [p.number for p in schedule] == list(range(1, 61))


class TestTotalInterest:
    def test_matches_payments_minus_principal_within_rounding(self):
        payment = monthly_payment(20_000, 0.05, 60)
        interest = total_interest(20_000, 0.05, 60)
        assert interest == pytest.approx(payment * 60 - 20_000, abs=1.0)

    def test_zero_rate_loan_costs_no_interest(self):
        assert total_interest(12_000, 0, 24) == 0.00

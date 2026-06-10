"""The GOOD suite — late fee policy.

The fee policy is all boundaries: a grace period that ends at day 10, a
percentage-vs-minimum split, and an escalation after day 30. Each
boundary gets a test on BOTH sides with exact dollar amounts.
"""

import pytest

from loancalc import LoanError, late_fee


class TestGracePeriod:
    def test_on_time_payment_has_no_fee(self):
        assert late_fee(500, 0) == 0.00

    def test_day_10_is_the_last_day_of_grace(self):
        assert late_fee(500, 10) == 0.00

    def test_day_11_is_charged(self):
        assert late_fee(500, 11) == 25.00  # 5% of $500


class TestFeeAmount:
    def test_five_percent_of_a_large_payment(self):
        assert late_fee(1_000, 15) == 50.00

    def test_minimum_fee_applies_to_small_payments(self):
        # 5% of $100 is $5, but the floor is $15.
        assert late_fee(100, 15) == 15.00

    def test_crossover_point_where_percentage_equals_minimum(self):
        assert late_fee(300, 15) == 15.00


class TestEscalation:
    def test_day_30_is_not_yet_escalated(self):
        assert late_fee(300, 30) == 15.00

    def test_day_31_adds_the_25_dollar_escalation(self):
        assert late_fee(300, 31) == 40.00


class TestInvalidInputs:
    def test_non_positive_payment_is_rejected(self):
        with pytest.raises(LoanError, match="payment amount must be positive"):
            late_fee(0, 5)

    def test_negative_days_late_is_rejected(self):
        with pytest.raises(LoanError, match="days late cannot be negative"):
            late_fee(500, -1)

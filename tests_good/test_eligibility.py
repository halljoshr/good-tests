"""The GOOD suite — eligibility screening.

Each underwriting rule is tested at its boundary, and the denial
*reasons* are asserted — not just the boolean. A jr dev reading these
tests can reconstruct the underwriting policy without opening the code.
"""

import pytest

from loancalc import LoanError, check_eligibility


class TestApproval:
    def test_strong_applicant_is_approved_with_no_reasons(self):
        approved, reasons = check_eligibility(
            credit_score=720,
            annual_income=90_000,
            loan_amount=50_000,
            existing_monthly_debt=500,
        )
        assert approved is True
        assert reasons == []

    def test_credit_score_of_exactly_640_passes(self):
        approved, reasons = check_eligibility(640, 90_000, 50_000, 500)
        assert approved is True


class TestDenialReasons:
    def test_low_credit_score_is_the_only_reason_given(self):
        approved, reasons = check_eligibility(600, 90_000, 50_000, 500)
        assert approved is False
        assert reasons == ["credit score below 640"]

    def test_high_debt_to_income_is_named_with_the_ratio(self):
        approved, reasons = check_eligibility(720, 40_000, 50_000, 1_000)
        assert approved is False
        assert len(reasons) == 1
        assert "debt-to-income ratio" in reasons[0]
        assert "exceeds 43%" in reasons[0]

    def test_oversized_loan_reports_both_applicable_reasons(self):
        # A loan over 5x income also blows past the DTI cap, so the
        # applicant should see both reasons, not just the first one hit.
        approved, reasons = check_eligibility(720, 30_000, 200_000, 0)
        assert approved is False
        assert "loan amount exceeds 5x annual income" in reasons
        assert any("debt-to-income" in r for r in reasons)
        assert len(reasons) == 2


class TestInvalidInputs:
    @pytest.mark.parametrize("score", [299, 851])
    def test_impossible_credit_scores_are_rejected(self, score):
        with pytest.raises(LoanError, match="between 300 and 850"):
            check_eligibility(score, 90_000, 50_000, 500)

    def test_non_positive_income_is_rejected(self):
        with pytest.raises(LoanError, match="annual income must be positive"):
            check_eligibility(720, 0, 50_000, 500)

    def test_negative_existing_debt_is_rejected(self):
        with pytest.raises(LoanError, match="existing debt cannot be negative"):
            check_eligibility(720, 90_000, 50_000, -1)

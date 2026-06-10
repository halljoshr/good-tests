"""loancalc — a small loan math library used to demonstrate test quality."""

from loancalc.calculator import (
    LoanError,
    Payment,
    amortization_schedule,
    check_eligibility,
    late_fee,
    loan_summary,
    monthly_payment,
    total_interest,
)

__all__ = [
    "LoanError",
    "Payment",
    "amortization_schedule",
    "check_eligibility",
    "late_fee",
    "loan_summary",
    "monthly_payment",
    "total_interest",
]

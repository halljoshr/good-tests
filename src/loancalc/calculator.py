"""Loan calculations: payments, amortization, late fees, and eligibility.

All rates are decimals (0.06 == 6% APR). All money values are floats
rounded to cents — good enough for a teaching example; real money code
should use Decimal.
"""

from __future__ import annotations

from dataclasses import dataclass


class LoanError(Exception):
    """Raised for invalid loan inputs."""


@dataclass
class Payment:
    """One row of an amortization schedule."""

    number: int
    amount: float
    principal: float
    interest: float
    balance: float


def _validate_loan(principal: float, annual_rate: float, term_months: int) -> None:
    if principal <= 0:
        raise LoanError("principal must be positive")
    if annual_rate < 0:
        raise LoanError("annual rate cannot be negative")
    if annual_rate > 1:
        raise LoanError("annual rate must be a decimal, e.g. 0.06 for 6%")
    if term_months <= 0:
        raise LoanError("term must be at least 1 month")


def monthly_payment(principal: float, annual_rate: float, term_months: int) -> float:
    """Standard amortized monthly payment. Zero-rate loans divide evenly."""
    _validate_loan(principal, annual_rate, term_months)
    if annual_rate == 0:
        return round(principal / term_months, 2)
    r = annual_rate / 12
    factor = (1 + r) ** term_months
    return round(principal * r * factor / (factor - 1), 2)


def amortization_schedule(
    principal: float, annual_rate: float, term_months: int
) -> list[Payment]:
    """Month-by-month schedule. The final payment absorbs rounding drift."""
    payment = monthly_payment(principal, annual_rate, term_months)
    monthly_rate = annual_rate / 12
    balance = principal
    schedule: list[Payment] = []
    for n in range(1, term_months + 1):
        interest = round(balance * monthly_rate, 2)
        if n == term_months:
            principal_part = round(balance, 2)
            payment = round(balance + interest, 2)
        else:
            principal_part = round(payment - interest, 2)
        balance = round(balance - principal_part, 2)
        schedule.append(Payment(n, payment, principal_part, interest, balance))
    return schedule


def total_interest(principal: float, annual_rate: float, term_months: int) -> float:
    """Total interest paid over the life of the loan."""
    schedule = amortization_schedule(principal, annual_rate, term_months)
    return round(sum(p.interest for p in schedule), 2)


def late_fee(payment_amount: float, days_late: int) -> float:
    """Late fee policy: 10-day grace period, then max($15, 5%) of the
    payment, plus a $25 escalation once more than 30 days late."""
    if payment_amount <= 0:
        raise LoanError("payment amount must be positive")
    if days_late < 0:
        raise LoanError("days late cannot be negative")
    if days_late <= 10:
        return 0.0
    fee = max(15.0, payment_amount * 0.05)
    if days_late > 30:
        fee += 25.0
    return round(fee, 2)


def check_eligibility(
    credit_score: int,
    annual_income: float,
    loan_amount: float,
    existing_monthly_debt: float,
) -> tuple[bool, list[str]]:
    """Underwriting screen. Returns (approved, list of denial reasons).

    Assumes the requested loan at 8% APR over 120 months when computing
    the applicant's debt-to-income ratio.
    """
    if not 300 <= credit_score <= 850:
        raise LoanError("credit score must be between 300 and 850")
    if annual_income <= 0:
        raise LoanError("annual income must be positive")
    if existing_monthly_debt < 0:
        raise LoanError("existing debt cannot be negative")

    reasons: list[str] = []
    if credit_score < 640:
        reasons.append("credit score below 640")

    estimated_payment = monthly_payment(loan_amount, 0.08, 120)
    dti = (existing_monthly_debt + estimated_payment) / (annual_income / 12)
    if dti > 0.43:
        reasons.append(f"debt-to-income ratio {dti:.0%} exceeds 43%")

    if loan_amount > annual_income * 5:
        reasons.append("loan amount exceeds 5x annual income")

    return (len(reasons) == 0, reasons)


def loan_summary(principal: float, annual_rate: float, term_months: int) -> str:
    """Human-readable one-liner. Pure formatting — no business logic."""
    payment = monthly_payment(principal, annual_rate, term_months)
    interest = total_interest(principal, annual_rate, term_months)
    rate_text = f"{annual_rate:.2%}" if annual_rate else "0% (interest-free)"
    return (
        f"${principal:,.2f} loan at {rate_text} for {term_months} months: "
        f"${payment:,.2f}/month, ${interest:,.2f} total interest"
    )

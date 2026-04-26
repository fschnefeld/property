def monthly_payment(principal: float, annual_rate: float, years: int) -> float:
    if principal <= 0:
        return 0.0
    r = annual_rate / 12
    n = years * 12
    if r == 0:
        return principal / n
    return principal * r * (1 + r) ** n / ((1 + r) ** n - 1)


def total_interest(principal: float, annual_rate: float, years: int) -> float:
    m = monthly_payment(principal, annual_rate, years)
    return m * years * 12 - principal


def calc_max_budget(gross_annual_income: float, existing_debt: float,
                    savings: float, realkredit_rate: float, bank_rate: float,
                    max_gearing: float = 3.5) -> dict:
    """
    Danish lending rules (Finanstilsynet):
    - Gældfaktor: total new debt ≤ max_gearing × gross annual income (default 3.5×)
    - DSTI: monthly debt service ≤ 40% gross monthly income
    - LTV: realkredit ≤ 80%, bank top-loan ≤ 15%, min 5% own funds
    """
    gross_monthly = gross_annual_income / 12

    max_new_debt_gearing = max(0, max_gearing * gross_annual_income - existing_debt)

    max_monthly_service = 0.40 * gross_monthly
    r1 = realkredit_rate / 12
    n1 = 30 * 12
    factor_rk = r1 * (1 + r1) ** n1 / ((1 + r1) ** n1 - 1)
    r2 = bank_rate / 12
    n2 = 20 * 12
    factor_bk = r2 * (1 + r2) ** n2 / ((1 + r2) ** n2 - 1)
    combined_factor = 0.80 * factor_rk + 0.15 * factor_bk
    max_price_by_dsti = max_monthly_service / combined_factor if combined_factor > 0 else 0

    max_price_by_savings = savings / 0.05
    max_price_by_gearing = max_new_debt_gearing / 0.95
    max_price = min(max_price_by_dsti, max_price_by_gearing, max_price_by_savings)

    realkredit_amount = max_price * 0.80
    bank_loan_amount  = max_price * 0.15
    own_funds_needed  = max_price * 0.05

    monthly_realkredit = monthly_payment(realkredit_amount, realkredit_rate, 30)
    monthly_bank       = monthly_payment(bank_loan_amount, bank_rate, 20)
    total_monthly      = monthly_realkredit + monthly_bank
    dsti_pct           = total_monthly / gross_monthly * 100
    debt_factor        = (realkredit_amount + bank_loan_amount + existing_debt) / gross_annual_income

    return {
        "max_price":            max_price,
        "realkredit_amount":    realkredit_amount,
        "bank_loan_amount":     bank_loan_amount,
        "own_funds_needed":     own_funds_needed,
        "monthly_realkredit":   monthly_realkredit,
        "monthly_bank":         monthly_bank,
        "total_monthly":        total_monthly,
        "dsti_pct":             dsti_pct,
        "debt_factor":          debt_factor,
        "binding_constraint": (
            "Savings (5% rule)" if max_price == max_price_by_savings
            else "DSTI (40% rule)" if max_price == max_price_by_dsti
            else f"Gearing ({max_gearing:.1f}× rule)"
        ),
        "max_price_by_gearing": max_price_by_gearing,
        "max_price_by_dsti":    max_price_by_dsti,
        "max_price_by_savings": max_price_by_savings,
        "max_gearing":          max_gearing,
    }


def afdragsfrit_comparison(principal: float, annual_rate: float,
                            interest_only_years: int = 10,
                            total_years: int = 30) -> dict:
    """Compare full amortization vs interest-only for first N years then amortizing."""
    amort_monthly = monthly_payment(principal, annual_rate, total_years)
    amort_total_interest = total_interest(principal, annual_rate, total_years)

    io_monthly = principal * annual_rate / 12
    remaining_years = total_years - interest_only_years
    amort_after_monthly = monthly_payment(principal, annual_rate, remaining_years)

    interest_in_io_phase = io_monthly * interest_only_years * 12
    interest_in_amort_phase = total_interest(principal, annual_rate, remaining_years)
    io_total_interest = interest_in_io_phase + interest_in_amort_phase

    return {
        "amort_monthly":        amort_monthly,
        "io_monthly":           io_monthly,
        "amort_after_monthly":  amort_after_monthly,
        "amort_total_interest": amort_total_interest,
        "io_total_interest":    io_total_interest,
        "extra_interest":       io_total_interest - amort_total_interest,
        "monthly_saving_in_io": amort_monthly - io_monthly,
        "io_years":             interest_only_years,
        "remaining_years":      remaining_years,
    }


def fmt_dkk(amount: float) -> str:
    return f"kr. {amount:,.0f}"

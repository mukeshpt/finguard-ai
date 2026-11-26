import math
import re
import uuid
from typing import Any, Dict, List, Optional


def run_deterministic_math_checks(claim_text: str) -> List[Dict[str, Any]]:
    """
    Execute deterministic Python financial calculations against numbers, percentages,
    return rates, loan interest claims, and inflation claims found in the text.
    Never relies on LLM guesswork for arithmetic.
    """
    checks: List[Dict[str, Any]] = []
    lower = claim_text.lower()

    # 1. Sequential percentage change check (e.g., "increased by 50% and then decreased by 50%")
    seq_check = _check_sequential_percentage_changes(claim_text, lower)
    if seq_check:
        checks.append(seq_check)

    # 2. Periodic return annualization check (e.g., "5% per week", "15% per month", "1% daily")
    periodic_check = _check_periodic_return_annualization(claim_text, lower)
    if periodic_check:
        checks.append(periodic_check)

    # 3. Money doubling / multiplication time check (e.g., "double your money in 6 months / 2 years")
    doubling_check = _check_doubling_claim(claim_text, lower)
    if doubling_check:
        checks.append(doubling_check)

    # 4. Multi-year total return vs CAGR check (e.g., "100% return in 5 years" -> 14.87% CAGR, not 20%)
    cagr_check = _check_absolute_vs_cagr(claim_text, lower)
    if cagr_check:
        checks.append(cagr_check)

    # 5. Inflation / real return Fisher equation check
    inflation_check = _check_nominal_vs_real_return(claim_text, lower)
    if inflation_check:
        checks.append(inflation_check)

    # 6. Flat vs Reducing Balance loan rate check
    loan_check = _check_loan_interest_manipulation(claim_text, lower)
    if loan_check:
        checks.append(loan_check)

    # 7. Percentage-point vs. relative percentage confusion check (e.g., "from 4% to 6%, a 2% increase")
    pct_point_check = _check_percentage_point_confusion(claim_text, lower)
    if pct_point_check:
        checks.append(pct_point_check)

    return checks


def _check_sequential_percentage_changes(text: str, lower: str) -> Optional[Dict[str, Any]]:
    # Match two percentage moves with directional verbs
    pattern = re.compile(
        r"(increased|gained|rose|up|jumped|grew|decreased|dropped|fell|lost|down|declined)\s+(?:by\s+)?(\d+(?:\.\d+)?)\s*%"
        r".{0,80}?"
        r"(increased|gained|rose|up|jumped|grew|decreased|dropped|fell|lost|down|declined)\s+(?:by\s+)?(\d+(?:\.\d+)?)\s*%",
        re.IGNORECASE,
    )
    m = pattern.search(text)
    if not m:
        return None

    dir1, val1_str, dir2, val2_str = m.groups()
    v1 = float(val1_str)
    v2 = float(val2_str)
    pos_words = {"increased", "gained", "rose", "up", "jumped", "grew"}
    s1 = v1 if dir1.lower() in pos_words else -v1
    s2 = v2 if dir2.lower() in pos_words else -v2

    start_val = 100.0
    after_first = start_val * (1.0 + s1 / 100.0)
    after_second = after_first * (1.0 + s2 / 100.0)
    net_pct = round(((after_second - start_val) / start_val) * 100.0, 2)
    naive_additive = round(s1 + s2, 2)

    claims_break_even = any(
        kw in lower for kw in ("back at the original", "back to original", "back to zero", "break even", "breakeven", "same value", "no change", "unchanged")
    )
    claims_additive = re.search(rf"{abs(naive_additive):.0f}\s*%|net\s+(?:gain|profit|return)\s+of\s+{abs(naive_additive):.0f}", lower) is not None

    is_accurate: Optional[bool] = None
    if claims_break_even:
        is_accurate = abs(net_pct) < 0.05
    elif claims_additive and abs(naive_additive - net_pct) > 0.1:
        is_accurate = False
    elif abs(s1) == abs(s2) and (s1 * s2 < 0):
        # Equal percentage up & down never breaks even; mark check as warning if text implies parity
        is_accurate = False if claims_break_even else None

    step_by_step = [
        f"Assume an initial portfolio value of 100.00 units.",
        f"After first change ({s1:+.2f}%): 100.00 x (1 {s1/100:+.4f}) = {after_first:.2f} units.",
        f"After second change ({s2:+.2f}%): {after_first:.2f} x (1 {s2/100:+.4f}) = {after_second:.2f} units.",
        f"True compounded net change: {net_pct:+.2f}% (naive additive arithmetic would incorrectly suggest {naive_additive:+.2f}%).",
    ]

    if claims_break_even and abs(net_pct) >= 0.05:
        claimed_summary = "Claims portfolio returns to original value (0% net change)."
        severity = "high"
    elif claims_additive and abs(naive_additive - net_pct) > 0.1:
        claimed_summary = f"Implies additive net outcome ({naive_additive:+.2f}%)."
        severity = "high"
    elif claims_break_even and abs(net_pct) < 0.05:
        claimed_summary = f"Claims {s1:+.0f}% followed by {s2:+.0f}% returns to original value."
        severity = "info"
    else:
        claimed_summary = f"Sequential percentage moves of {s1:+.2f}% and {s2:+.2f}%."
        severity = "medium" if abs(naive_additive - net_pct) > 0.1 else "info"

    return {
        "id": f"math-seq-{uuid.uuid4().hex[:8]}",
        "check_type": "sequential_percentage_math",
        "title": "Sequential Percentage Compounding Check",
        "is_accurate": is_accurate,
        "claimed_summary": claimed_summary,
        "computed_summary": f"Net change is {net_pct:+.2f}% (ending at {after_second:.2f} from 100.00).",
        "formula": "Final = Initial * (1 + r1) * (1 + r2)",
        "step_by_step": step_by_step,
        "severity": severity,
    }


def _check_periodic_return_annualization(text: str, lower: str) -> Optional[Dict[str, Any]]:
    pattern = re.compile(
        r"(\d+(?:\.\d+)?)\s*%\s*(?:return|profit|interest|yield|gains?)?\s*(?:(?:per|every|a|/)\s*)?(daily|day|weekly|week|monthly|month|quarterly|quarter)",
        re.IGNORECASE,
    )
    m = pattern.search(text)
    if not m:
        return None

    rate = float(m.group(1))
    period = m.group(2).lower()
    periods_map = {
        "day": 252,
        "daily": 252,
        "week": 52,
        "weekly": 52,
        "month": 12,
        "monthly": 12,
        "quarter": 4,
        "quarterly": 4,
    }
    n_periods = periods_map.get(period, 12)
    r_dec = rate / 100.0
    simple_annual = round(rate * n_periods, 2)
    try:
        compounded_annual = round(((1.0 + r_dec) ** n_periods - 1.0) * 100.0, 2)
    except OverflowError:
        compounded_annual = float("inf")

    unrealistic = compounded_annual > 30.0 or simple_annual > 30.0
    is_guaranteed = any(kw in lower for kw in ("guarantee", "risk-free", "risk free", "assured", "100% safe", "fixed return"))

    return {
        "id": f"math-periodic-{uuid.uuid4().hex[:8]}",
        "check_type": "periodic_return_annualization",
        "title": "Annualized Yield Equivalence Check",
        "is_accurate": False if (unrealistic and is_guaranteed) else None,
        "claimed_summary": f"Promises or cites {rate:.2f}% per {period}.",
        "computed_summary": (
            f"Simple annualized = {simple_annual:,.2f}%/yr; Compounded APY = "
            f"{'astronomical (>1M%)' if compounded_annual > 1_000_000 else f'{compounded_annual:,.2f}%/yr'}."
        ),
        "formula": f"APY = (1 + r)^{n_periods} - 1",
        "step_by_step": [
            f"Period rate: {rate:.2f}% over {n_periods} periods/year.",
            f"Non-compounded annual equivalent: {rate:.2f}% x {n_periods} = {simple_annual:,.2f}%.",
            f"Compounded annual equivalent (APY): (1 + {r_dec:.4f})^{n_periods} - 1 = {compounded_annual:,.2f}%."
            if compounded_annual <= 1_000_000
            else f"Compounded annual equivalent exceeds 1,000,000% per year, mathematically unsustainable in regulated capital markets.",
            "Compare against sovereign risk-free benchmarks (~6.5%–7.5% p.a. in India / ~4%–5% p.a. US Treasuries).",
        ],
        "severity": "high" if unrealistic else "medium",
    }


def _check_doubling_claim(text: str, lower: str) -> Optional[Dict[str, Any]]:
    pattern = re.compile(
        r"(?:double|2x|triple|3x)\s+(?:your\s+)?(?:money|investment|capital|wealth)?\s*(?:in|within)\s+(\d+(?:\.\d+)?)\s+(days?|weeks?|months?|years?)",
        re.IGNORECASE,
    )
    m = pattern.search(text)
    if not m:
        return None

    qty = float(m.group(1))
    unit = m.group(2).lower().rstrip("s")
    if qty <= 0:
        return None

    years = {"day": qty / 365.0, "week": qty / 52.0, "month": qty / 12.0, "year": qty}[unit]
    multiplier = 3.0 if ("triple" in m.group(0).lower() or "3x" in m.group(0).lower()) else 2.0
    required_cagr = round(((multiplier ** (1.0 / max(years, 1e-4))) - 1.0) * 100.0, 2)

    return {
        "id": f"math-double-{uuid.uuid4().hex[:8]}",
        "check_type": "doubling_cagr",
        "title": "Implied CAGR for Capital Multiplication",
        "is_accurate": False if required_cagr > 35.0 else None,
        "claimed_summary": f"Claims {multiplier:.0f}x capital growth in {qty:g} {unit}(s).",
        "computed_summary": f"Requires an implied compounded annual growth rate (CAGR) of {required_cagr:,.2f}% per year.",
        "formula": "CAGR = (Target / Initial)^(1 / Years) - 1",
        "step_by_step": [
            f"Target multiple: {multiplier:.1f}x over {years:.3f} years.",
            f"Implied CAGR = ({multiplier:.1f})^(1 / {years:.3f}) - 1 = {required_cagr:,.2f}% per annum.",
            "For context, long-term diversified equity index returns historically average ~10%–13% CAGR; guaranteed returns above ~8%–10% carry extreme fraud or capital-loss risk.",
        ],
        "severity": "high" if required_cagr > 25.0 else "medium",
    }


def _check_absolute_vs_cagr(text: str, lower: str) -> Optional[Dict[str, Any]]:
    pattern = re.compile(
        r"(\d+(?:\.\d+)?)\s*%\s*(?:total\s+|absolute\s+)?(?:return|growth|gain|profit)\s+(?:in|over)\s+(\d+(?:\.\d+)?)\s+years?",
        re.IGNORECASE,
    )
    m = pattern.search(text)
    if not m:
        return None
    total_pct = float(m.group(1))
    years = float(m.group(2))
    if years <= 1.0:
        return None

    ending_multiple = 1.0 + total_pct / 100.0
    cagr = round(((ending_multiple ** (1.0 / years)) - 1.0) * 100.0, 2)
    naive_avg = round(total_pct / years, 2)

    claims_naive = re.search(rf"{naive_avg:.0f}\s*%\s*(?:per\s+year|annual|p\.a\.)", lower) is not None
    return {
        "id": f"math-cagr-{uuid.uuid4().hex[:8]}",
        "check_type": "absolute_vs_cagr",
        "title": "Absolute Return vs. Annualized CAGR",
        "is_accurate": False if claims_naive and abs(naive_avg - cagr) > 1.0 else None,
        "claimed_summary": f"Cites {total_pct:.1f}% total return over {years:g} years.",
        "computed_summary": f"True CAGR is {cagr:.2f}%/year (simple division gives {naive_avg:.2f}%/year, which overstates annual compounding).",
        "formula": "CAGR = (1 + R_total)^(1 / n) - 1",
        "step_by_step": [
            f"Ending value multiple: 1 + {total_pct/100:.4f} = {ending_multiple:.4f}x.",
            f"CAGR over {years:g} years: ({ending_multiple:.4f})^(1/{years:g}) - 1 = {cagr:.2f}% p.a.",
            f"Simple division ({total_pct:.1f}% / {years:g} = {naive_avg:.2f}%) ignores compounding and exaggerates annualized performance.",
        ],
        "severity": "medium" if abs(naive_avg - cagr) > 1.0 else "info",
    }


def _check_nominal_vs_real_return(text: str, lower: str) -> Optional[Dict[str, Any]]:
    ret_match = re.search(r"(\d+(?:\.\d+)?)\s*%\s*(?:fd|bond|interest|return|yield)", lower)
    inf_match = re.search(r"(\d+(?:\.\d+)?)\s*%\s*inflation", lower)
    if not (ret_match and inf_match):
        return None

    nom = float(ret_match.group(1))
    inf = float(inf_match.group(1))
    real_pct = round((((1.0 + nom / 100.0) / (1.0 + inf / 100.0)) - 1.0) * 100.0, 2)
    return {
        "id": f"math-real-{uuid.uuid4().hex[:8]}",
        "check_type": "fisher_real_return",
        "title": "Nominal vs. Inflation-Adjusted Real Return",
        "is_accurate": None,
        "claimed_summary": f"Nominal rate {nom:.2f}% alongside {inf:.2f}% inflation.",
        "computed_summary": f"Pre-tax real purchasing-power return is {real_pct:+.2f}% (Fisher equation).",
        "formula": "r_real = (1 + r_nominal) / (1 + inflation) - 1",
        "step_by_step": [
            f"Nominal factor: 1 + {nom/100:.4f} = {1 + nom/100:.4f}.",
            f"Inflation deflator: 1 + {inf/100:.4f} = {1 + inf/100:.4f}.",
            f"Real return = ({1 + nom/100:.4f} / {1 + inf/100:.4f}) - 1 = {real_pct:+.2f}% before income tax.",
        ],
        "severity": "medium" if real_pct <= 0 else "info",
    }


def _check_loan_interest_manipulation(text: str, lower: str) -> Optional[Dict[str, Any]]:
    if "loan" not in lower and "emi" not in lower and "interest" not in lower and "flat" not in lower:
        return None
    flat_match = re.search(r"(\d+(?:\.\d+)?)\s*%\s*(?:flat|p\.a\.\s*flat)", lower)
    if flat_match:
        flat_rate = float(flat_match.group(1))
        # Typical 3-year monthly reducing equivalent approximation via exact IRR Newton check for 36 months
        months = 36
        principal = 100000.0
        total_interest = principal * (flat_rate / 100.0) * 3.0
        emi = (principal + total_interest) / months
        reducing_annual = _solve_effective_annual_from_emi(principal, emi, months)
        return {
            "id": f"math-loan-{uuid.uuid4().hex[:8]}",
            "check_type": "flat_vs_reducing_apr",
            "title": "Flat Interest Rate vs. Effective Reducing-Balance APR",
            "is_accurate": False if "same as" in lower or "only" in lower else None,
            "claimed_summary": f"Quotes {flat_rate:.2f}% flat interest rate.",
            "computed_summary": f"For a standard 36-month amortizing loan, {flat_rate:.2f}% flat equals ~{reducing_annual:.2f}% effective reducing-balance APR.",
            "formula": "PV = Sum_{t=1..N} EMI / (1 + r_monthly)^t",
            "step_by_step": [
                f"On 100,000 principal at {flat_rate:.2f}% flat for 3 years: total interest = {total_interest:,.0f}, monthly EMI = {emi:,.2f}.",
                f"Because principal declines monthly while interest stays charged on full initial principal, true reducing APR is ~{reducing_annual:.2f}%.",
                "Always require the lender's Key Fact Statement (KFS) showing annualized APR per RBI digital lending norms.",
            ],
            "severity": "high",
        }

    monthly_loan = re.search(r"(\d+(?:\.\d+)?)\s*%\s*(?:per\s+month|monthly)\s*(?:interest|loan)", lower)
    if monthly_loan:
        m_rate = float(monthly_loan.group(1))
        ear = round(((1.0 + m_rate / 100.0) ** 12 - 1.0) * 100.0, 2)
        return {
            "id": f"math-loan-m-{uuid.uuid4().hex[:8]}",
            "check_type": "monthly_loan_apr",
            "title": "Monthly Loan Rate Annualization",
            "is_accurate": None,
            "claimed_summary": f"Quotes {m_rate:.2f}% monthly borrowing rate.",
            "computed_summary": f"Compounded Effective Annual Rate (EAR) = {ear:.2f}%/year (simple = {m_rate * 12:.2f}%/year).",
            "formula": "EAR = (1 + r_month)^12 - 1",
            "step_by_step": [
                f"Monthly rate {m_rate:.2f}% corresponds to {m_rate*12:.2f}% nominal APR and {ear:.2f}% compounded EAR.",
                "Check processing fees, GST on fees, and penal charges before signing.",
            ],
            "severity": "medium" if m_rate >= 1.5 else "info",
        }
    return None


def _solve_effective_annual_from_emi(principal: float, emi: float, months: int) -> float:
    low, high = 0.0001, 0.25
    for _ in range(60):
        mid = (low + high) / 2.0
        pv = emi * (1.0 - (1.0 + mid) ** (-months)) / mid
        if pv > principal:
            low = mid
        else:
            high = mid
    monthly = (low + high) / 2.0
    return round(monthly * 12.0 * 100.0, 2)


def _check_percentage_point_confusion(text: str, lower: str) -> Optional[Dict[str, Any]]:
    pattern = re.compile(
        r"from\s+(\d+(?:\.\d+)?)\s*%\s+to\s+(\d+(?:\.\d+)?)\s*%"
        r"(?:.{0,40}?(?:only\s+)?(?:a\s+)?(\d+(?:\.\d+)?)\s*%\s*(?:increase|rise|jump|drop|decrease|change|cut))?",
        re.IGNORECASE,
    )
    m = pattern.search(text)
    if not m:
        return None
    start_pct = float(m.group(1))
    end_pct = float(m.group(2))
    if start_pct == 0:
        return None
    pp_diff = round(end_pct - start_pct, 2)
    rel_pct = round(((end_pct - start_pct) / start_pct) * 100.0, 2)
    claimed_diff_str = m.group(3)
    claimed_diff = float(claimed_diff_str) if claimed_diff_str else None

    confused = (
        claimed_diff is not None
        and abs(abs(pp_diff) - claimed_diff) < 0.1
        and abs(abs(rel_pct) - claimed_diff) > 1.0
    )

    return {
        "id": f"math-pp-{uuid.uuid4().hex[:8]}",
        "check_type": "percentage_point_vs_relative",
        "title": "Percentage Points vs. Relative Percentage Change",
        "is_accurate": False if confused else None,
        "claimed_summary": (
            f"States change from {start_pct:g}% to {end_pct:g}% as a {claimed_diff:g}% change."
            if claimed_diff is not None
            else f"Compares rate shift from {start_pct:g}% to {end_pct:g}%."
        ),
        "computed_summary": (
            f"Absolute shift is {pp_diff:+.2f} percentage points, which equals a {rel_pct:+.2f}% relative change."
        ),
        "formula": "Relative % = ((New - Old) / Old) * 100",
        "step_by_step": [
            f"Absolute difference: {end_pct:g}% - {start_pct:g}% = {pp_diff:+.2f} percentage points.",
            f"Relative proportional change: ({pp_diff:+.2f} / {start_pct:g}) x 100 = {rel_pct:+.2f}%.",
            "Confusing percentage points with relative percentage change understates or distorts rate/tax shocks.",
        ],
        "severity": "high" if confused else "info",
    }

import re
from typing import Any, Dict, List


def detect_financial_manipulation(
    claim_text: str,
    math_checks: List[Dict[str, Any]],
    extraction_meta: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """
    Detect the 12 specialized financial misinformation & manipulation patterns,
    returning structured explanations of what is suspicious, why, evidence, missing info,
    and what the user should verify independently.
    """
    flags: List[Dict[str, Any]] = []
    lower = claim_text.lower()

    # 1 & 2. Guaranteed high-return promises / fake financial promises
    if re.search(
        r"\b(guaranteed|assured|risk[-\s]?free|100%\s*safe|fixed\s+daily|zero\s+risk|no\s+loss)\b",
        lower,
    ) and re.search(r"(\d+\s*%|return|profit|income|double|triple|crypto|trading|forex|stock|mutual\s+fund)", lower):
        flags.append({
            "pattern_id": "guaranteed_high_return",
            "title": "Guaranteed or Risk-Free Return Promise",
            "category": "Investment Returns",
            "severity": "high",
            "what_is_suspicious": "Pairs market-linked or speculative assets with 'guaranteed', 'risk-free', or 'assured' profit language.",
            "why_suspicious": "Regulated market instruments (equities, mutual funds, crypto, forex) carry market risk by law. SEBI and SEC strictly prohibit investment advisers and intermediaries from assuring guaranteed market returns.",
            "evidence_supporting_concern": "SEBI Investment Advisers Regulations & RBI investor alerts prohibit assured-return marketing on market-linked products.",
            "missing_information": "SEBI/SEC registration number of the entity, audited performance disclosures, risk-disclosure document, and capital-loss terms.",
            "what_to_verify": "Verify the promoter's SEBI registration ID on sebi.gov.in or SEC EDGAR/BrokerCheck before transferring any funds.",
        })

    # 3 & 12. Financial scams / Telegram/WhatsApp signal groups / urgency pressure
    if re.search(
        r"\b(whatsapp|telegram|join\s+(?:our\s+)?(?:vip|premium)\s+group|dm\s+now|limited\s+slots|act\s+now|send\s+upi|deposit\s+to\s+unlock|insider\s+tip|multibagger\s+sure\s+shot)\b",
        lower,
    ):
        flags.append({
            "pattern_id": "social_signal_scam_funnel",
            "title": "Social Messaging / Signal-Group Scam Funnel",
            "category": "Financial Scams",
            "severity": "high",
            "what_is_suspicious": "Directs users to private messaging channels, urgency funnels, or upfront deposits for 'sure-shot' tips.",
            "why_suspicious": "Pump-and-dump operators, fake brokerage apps, and advance-fee frauds routinely use WhatsApp/Telegram groups and artificial urgency to evade regulatory oversight.",
            "evidence_supporting_concern": "SEBI & NSE investor caution notices repeatedly warn against unauthorized stock-tip groups on WhatsApp and Telegram.",
            "missing_information": "Verified corporate legal name, regulated custodian bank account, and official exchange broker membership ID.",
            "what_to_verify": "Check NSE/BSE registered member directories and never transfer investment funds to personal UPI IDs or unverified apps.",
        })

    # 4. Fake government financial scheme announcements
    if re.search(
        r"\b(pm|prime\s+minister|rbi|government|ministry\s+of\s+finance|central\s+govt|sbi|nirmala)\b",
        lower,
    ) and re.search(
        r"\b(free\s+(?:money|cash|laptop|subsidy|loan)|direct\s+transfer|click\s+link\s+to\s+claim|register\s+aadhaar|₹\s*\d{4,6}\s+for\s+all|0%\s+govt\s+loan|banned\s+notes\s+tomorrow|demonetiz)\b",
        lower,
    ):
        flags.append({
            "pattern_id": "fake_govt_scheme",
            "title": "Unverified Government / Central Bank Scheme Claim",
            "category": "Government Financial Schemes",
            "severity": "high",
            "what_is_suspicious": "Attributes sweeping cash handouts, emergency currency bans, or instant zero-cost loans to government bodies or RBI.",
            "why_suspicious": "Fraudulent viral forwards impersonate RBI, Ministry of Finance, or welfare schemes to harvest Aadhaar/banking credentials or spread panic.",
            "evidence_supporting_concern": "PIB Fact Check and RBI official press releases exclusively announce statutory schemes on .gov.in / .org.in portals — never via forwarded links.",
            "missing_information": "Official Gazette notification number, PIB press release ID, or verifiable .gov.in/.org.in circular URL.",
            "what_to_verify": "Cross-check the exact scheme title on pib.gov.in and rbi.org.in before clicking links or sharing personal documents.",
        })

    # 5 & 7. Percentage or mathematical manipulation (driven by deterministic Python checks)
    for mc in math_checks:
        if mc.get("is_accurate") is False or mc.get("severity") == "high":
            flags.append({
                "pattern_id": f"math_{mc['check_type']}",
                "title": f"Numerical / Return Distortion: {mc['title']}",
                "category": "Investment Returns",
                "severity": "high",
                "what_is_suspicious": mc["claimed_summary"],
                "why_suspicious": mc["computed_summary"],
                "evidence_supporting_concern": f"Deterministic Python verification ({mc['formula']}): " + " ".join(mc["step_by_step"][:2]),
                "missing_information": "Exact starting capital, compounding frequency, fee deductions, and tax drag.",
                "what_to_verify": "Recompute compounded returns using CAGR/APY formulas and compare net after-tax returns.",
            })

    # 6. Cherry-picked historical data / past performance presented as future guarantee
    if re.search(
        r"\b(always\s+gives|never\s+lost\s+money|since\s+20\d{2}\s+it\s+only\s+went\s+up|100%\s+win\s+rate|backtest\s+proves|last\s+month\s+gave\s+\d+%)\b",
        lower,
    ):
        flags.append({
            "pattern_id": "cherry_picked_history",
            "title": "Cherry-Picked Historical Performance / Survivorship Bias",
            "category": "Stock Market",
            "severity": "medium",
            "what_is_suspicious": "Extrapolates a selective short-term rally or backtest as a permanent guarantee.",
            "why_suspicious": "Selecting favorable start/end windows hides drawdowns, volatility, and survivorship bias; past returns do not guarantee future performance.",
            "evidence_supporting_concern": "SEBI mutual fund & PMS marketing guidelines mandate standard multi-year trailing benchmarks and risk disclaimers.",
            "missing_information": "Full 5-to-10-year rolling returns, maximum drawdown, benchmark comparison (e.g. Nifty 50 TRI), and Sharpe ratio.",
            "what_to_verify": "Inspect full multi-cycle performance against a broad market index including bear-market periods.",
        })

    # 8. False cryptocurrency claims
    if re.search(r"\b(crypto|bitcoin|btc|eth|usdt|token|coin|web3|airdrop)\b", lower) and re.search(
        r"\b(rbi\s+(?:approved|backed|legal\s+tender)|zero\s+tax|tax[-\s]?free|guaranteed\s+listing|100x\s+confirmed|govt\s+coin)\b",
        lower,
    ):
        flags.append({
            "pattern_id": "false_crypto_claim",
            "title": "Misleading Cryptocurrency Regulatory or Tax Claim",
            "category": "Cryptocurrency",
            "severity": "high",
            "what_is_suspicious": "Claims crypto assets are RBI-backed legal tender, tax-free in India, or guaranteed to multiply.",
            "why_suspicious": "Private cryptocurrencies are not legal tender in India; Section 115BBH of the Income Tax Act imposes a flat 30% tax on VDA gains plus 1% TDS under Section 194S.",
            "evidence_supporting_concern": "Income Tax Act Sections 115BBH & 194S and RBI statements distinguishing CBDC (e-Rupee) from private cryptocurrencies.",
            "missing_information": "Jurisdiction, actual tax residency rules, smart-contract audit report, and exchange FIU-IND compliance status.",
            "what_to_verify": "Verify tax obligations on incometax.gov.in and regulatory advisories on rbi.org.in.",
        })

    # 9. Fake stock market predictions
    if re.search(r"\b(nifty|sensex|banknifty|stock|share|ipo|nasdaq|s&p\s*500)\b", lower) and re.search(
        r"\b(will\s+definitely\s+hit|100%\s+sure\s+to\s+reach|confirmed\s+target|guaranteed\s+circuit|tomorrow\s+it\s+will\s+double)\b",
        lower,
    ):
        flags.append({
            "pattern_id": "deterministic_market_prediction",
            "title": "Unverifiable Certainty in Market Price Prediction",
            "category": "Stock Market",
            "severity": "medium",
            "what_is_suspicious": "Presents future equity or index prices with absolute certainty.",
            "why_suspicious": "Future asset prices depend on stochastic macroeconomic, earnings, and liquidity variables; no legitimate analyst can guarantee price targets.",
            "evidence_supporting_concern": "SEBI Research Analyst Regulations prohibit presenting speculative projections as assured outcomes.",
            "missing_information": "Valuation methodology, earnings assumptions, downside risks, and analyst conflict-of-interest disclosures.",
            "what_to_verify": "Treat price forecasts as probabilistic scenarios rather than certainty, and review company filings on NSE/BSE.",
        })

    # 10. Outdated financial news / recycled circulars presented as breaking news
    stale_years = re.findall(r"\b(201[4-9]|202[0-3])\b", claim_text)
    urgency_words = re.search(r"\b(breaking|today|just\s+announced|from\s+tomorrow|new\s+rule|urgent|effective\s+immediately)\b", lower)
    if stale_years and urgency_words:
        flags.append({
            "pattern_id": "outdated_news_as_current",
            "title": "Potentially Outdated Financial News Framed as Current",
            "category": "Banking",
            "severity": "high",
            "what_is_suspicious": f"Combines urgent current framing ('breaking/today/from tomorrow') with older year references ({', '.join(sorted(set(stale_years)))}).",
            "why_suspicious": "Recycled circulars (e.g., past RBI policy updates or historical tax deadlines) frequently recirculate on social media as new emergencies.",
            "evidence_supporting_concern": "Date discrepancy detected between stated urgency cues and embedded calendar years.",
            "missing_information": "Original circular number, effective date, and confirmation that the rule has not been superseded.",
            "what_to_verify": "Check the latest master circular date on the issuing regulator's website.",
        })

    # 11. Context manipulation (missing baseline, fees, dates, or visual chart truncation)
    if extraction_meta.get("visual_chart_warnings"):
        for warn in extraction_meta["visual_chart_warnings"]:
            flags.append({
                "pattern_id": "visual_chart_manipulation",
                "title": "Potential Visual / Chart Presentation Distortion",
                "category": "Investment Returns",
                "severity": "medium",
                "what_is_suspicious": warn,
                "why_suspicious": "Truncated Y-axes or omitted baselines make minor fluctuations appear dramatically steep.",
                "evidence_supporting_concern": "OCR axis label inspection from uploaded screenshot.",
                "missing_information": "Full axis range starting from 0, exact start/end dates, and benchmark overlay.",
                "what_to_verify": "Replot the underlying numeric data on a zero-based scale or full multi-year window.",
            })

    # 12. Cherry-picked date ranges & apples-to-oranges product comparisons
    if re.search(
        r"\b(march\s+2020\s+(?:low|bottom)|covid\s+(?:low|crash)|best\s+\d+\s+(?:months?|years?)|last\s+\d+\s+months?\s+annualized|since\s+2020\s+low)\b",
        lower,
    ):
        flags.append({
            "pattern_id": "cherry_picked_date_range",
            "title": "Cherry-Picked Start/End Date Window",
            "category": "Stock Market",
            "severity": "medium",
            "what_is_suspicious": "Measures performance starting from an extreme market trough or unusually short rally.",
            "why_suspicious": "Anchoring returns at a market crash bottom or annualizing a brief bull streak artificially inflates long-term expectations.",
            "evidence_supporting_concern": "OECD & SEBI performance disclosure principles prohibit selective window cherry-picking without rolling multi-year context.",
            "missing_information": "1Y, 3Y, 5Y, and 10Y trailing CAGR from neutral start dates plus maximum peak-to-trough drawdown.",
            "what_to_verify": "Inspect point-to-point returns across full market cycles including prior peak dates.",
        })

    if re.search(
        r"\b(better\s+than\s+(?:fd|fixed\s+deposit|ppf|bank)|beats\s+fd\s+with\s+(?:no|zero)\s+risk|safe\s+as\s+(?:fd|govt\s+bond)|compare(?:d)?\s+to\s+fd)\b",
        lower,
    ) and re.search(r"\b(crypto|f&o|options?|futures?|equity|small[-\s]?cap|stock|trading|p2p|chit)\b", lower):
        flags.append({
            "pattern_id": "inappropriate_product_comparison",
            "title": "Inappropriate Risk-Blind Product Comparison",
            "category": "Personal Finance",
            "severity": "medium",
            "what_is_suspicious": "Compares volatile, uninsured, or capital-at-risk products directly against insured bank deposits (FD/PPF) without adjusting for risk.",
            "why_suspicious": "Bank FDs carry statutory deposit insurance (DICGC up to ₹5L) and contractual principal stability, whereas equities, crypto, and P2P lending risk capital loss.",
            "evidence_supporting_concern": "SEBI & RBI consumer guidance mandates comparing instruments on risk-adjusted, post-tax, and liquidity-equivalent terms.",
            "missing_information": "Volatility (standard deviation), counterparty default risk, lock-in period, and tax treatment differences.",
            "what_to_verify": "Evaluate worst-case capital loss and deposit-insurance status before shifting emergency funds out of insured deposits.",
        })

    # Generic context check when high return numbers appear without timeframe, fees, or risk disclosure
    if re.search(r"\b\d{2,3}\s*%\b", lower) and not re.search(r"\b(risk|loss|volatile|subject\s+to|tax|fee|expense|cagr|annual|year|month)\b", lower):
        flags.append({
            "pattern_id": "missing_risk_and_context",
            "title": "Missing Timeframe, Fee, and Risk Context",
            "category": "Personal Finance",
            "severity": "low",
            "what_is_suspicious": "Quotes prominent percentage figures without specifying time horizon, fees, taxes, or downside risk.",
            "why_suspicious": "Percentages without denominators, time windows, or net-of-fee context routinely mislead retail investors.",
            "evidence_supporting_concern": "Absence of timeframe, tax treatment, or risk-disclosure qualifiers in claim text.",
            "missing_information": "Holding period, annualized vs. cumulative basis, fees/loads, and capital-loss risk.",
            "what_to_verify": "Ask whether the quoted percentage is cumulative or annualized, gross or net of fees and taxes.",
        })

    return flags

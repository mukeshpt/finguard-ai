import re
from typing import Dict, List, Tuple


CATEGORY_KEYWORDS: List[Tuple[str, List[str]]] = [
    ("Financial Scams", ["whatsapp", "telegram", "guaranteed profit", "double your money", "send upi", "ponzi", "mlm", "sure shot", "insider tip", "recovery agent", "vip group"]),
    ("Government Financial Schemes", ["pm ", "prime minister", "yojana", "subsidy", "govt scheme", "government scheme", "pib", "aadhaar", "jan dhan", "sukanya", "ppf", "epf", "atal pension"]),
    ("Cryptocurrency", ["crypto", "bitcoin", "btc", "ethereum", "eth", "usdt", "blockchain", "vda", "token", "coin", "web3", "nft", "cbdc", "e-rupee"]),
    ("Taxation", ["tax", "tds", "income tax", "gst", "115bbh", "194s", "capital gains", "stcg", "ltcg", "80c", "itr", "rebate"]),
    ("Loans and Credit", ["loan", "emi", "apr", "interest rate", "flat rate", "reducing balance", "credit score", "cibil", "mortgage", "nbfc", "kfs", "digital lending"]),
    ("Insurance", ["insurance", "irdai", "lic", "term plan", "ulip", "endowment", "sum assured", "premium", "claim settlement"]),
    ("Mutual Funds", ["mutual fund", "sip", "nav", "expense ratio", "amfi", "elss", "aum", "sebi", "index fund", "etf"]),
    ("Stock Market", ["stock", "share", "nifty", "sensex", "nse", "bse", "ipo", "equity", "dividend", "f&o", "options", "futures", "market cap", "sec"]),
    ("Banking", ["rbi", "reserve bank", "bank", "fd", "fixed deposit", "savings", "upi", "neft", "rtgs", "repo rate", "dicgc", "2000 note", "demonet"]),
    ("Inflation", ["inflation", "cpi", "wpi", "purchasing power", "real return", "cost of living", "deflation"]),
    ("Economy", ["gdp", "fiscal deficit", "imf", "world bank", "oecd", "recession", "unemployment", "forex reserve", "current account"]),
    ("Investment Returns", ["return", "cagr", "apy", "yield", "compounding", "portfolio", "asset", "wealth", "backtest", "drawdown"]),
    ("Personal Finance", ["budget", "emergency fund", "retirement", "saving", "debt", "net worth"]),
]

KNOWN_ORGS = [
    "RBI", "Reserve Bank of India", "SEBI", "Ministry of Finance", "PIB", "NSO",
    "NSE", "BSE", "IRDAI", "AMFI", "DICGC", "Income Tax Department",
    "World Bank", "IMF", "OECD", "WHO", "SEC", "Federal Reserve", "FED",
    "SBI", "LIC", "HDFC", "ICICI",
]


def split_into_claims(text: str, max_claims: int = 5) -> List[str]:
    """
    Separate multi-claim financial text into individual verifiable statements,
    preserving clause boundaries while discarding empty boilerplate.
    """
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []

    # Split on sentence punctuation followed by whitespace, avoiding decimal numbers (e.g. 6.5%)
    raw_sentences = re.split(r"(?<!\d)(?<=[.!?])\s+(?=[A-Z0-9₹$€\"'(])", normalized)
    candidates: List[str] = []
    for sent in raw_sentences:
        s = sent.strip()
        if len(s) < 12:
            continue
        # Further split compound "Moreover / However / Also / Therefore" clauses only if very long
        if len(s) > 220:
            sub_parts = re.split(r";\s+", s)
            candidates.extend(p.strip() for p in sub_parts if len(p.strip()) >= 12)
        else:
            candidates.append(s)

    if not candidates:
        candidates = [normalized]

    # Prioritize sentences containing numbers, percentages, currencies, or financial verbs
    scored = []
    for idx, c in enumerate(candidates):
        has_num = 2 if re.search(r"(\d+%|[₹$€]\s*\d|\b\d{4}\b)", c) else 0
        has_fin = 1 if classify_claim_domain(c) != "Personal Finance" else 0
        scored.append((has_num + has_fin, idx, c))

    if len(scored) > max_claims:
        scored.sort(key=lambda x: (-x[0], x[1]))
        selected = sorted(scored[:max_claims], key=lambda x: x[1])
        return [item[2] for item in selected]

    return [item[2] for item in scored]


def classify_claim_domain(claim_text: str) -> str:
    lower = claim_text.lower()
    best_cat = "Personal Finance"
    best_hits = 0
    for category, keywords in CATEGORY_KEYWORDS:
        hits = sum(1 for kw in keywords if kw in lower)
        if hits > best_hits:
            best_hits = hits
            best_cat = category
    return best_cat


def extract_financial_entities(claim_text: str) -> Dict[str, List[str]]:
    percentages = list(dict.fromkeys(re.findall(r"[+-]?\d+(?:\.\d+)?\s*%", claim_text)))
    currencies = list(
        dict.fromkeys(
            re.findall(
                r"(?:₹|Rs\.?|INR|\$|USD|€|EUR|£)\s?\d[\d,]*(?:\.\d+)?(?:\s*(?:crore|lakh|million|billion|trillion|k|m|b))?",
                claim_text,
                re.IGNORECASE,
            )
        )
    )
    dates = list(
        dict.fromkeys(
            re.findall(
                r"\b(?:20\d{2}|19\d{2}|Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?(?:\s+\d{1,2},?\s+\d{4})?)\b",
                claim_text,
                re.IGNORECASE,
            )
        )
    )
    all_nums = list(dict.fromkeys(re.findall(r"(?<![A-Za-z])\d[\d,]*(?:\.\d+)?(?:\s*(?:days?|weeks?|months?|years?|x))?", claim_text, re.IGNORECASE)))
    orgs = [org for org in KNOWN_ORGS if re.search(rf"\b{re.escape(org)}\b", claim_text, re.IGNORECASE)]

    return {
        "numbers": all_nums[:12],
        "percentages": percentages[:10],
        "currencies": currencies[:10],
        "dates": dates[:10],
        "organizations": list(dict.fromkeys(orgs))[:10],
    }

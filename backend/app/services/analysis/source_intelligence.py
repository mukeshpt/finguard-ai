from datetime import datetime, timezone
from typing import Dict, Tuple
from urllib.parse import urlparse


AUTHORITATIVE_PUBLISHERS: Dict[str, Dict[str, object]] = {
    "rbi.org.in": {
        "publisher": "Reserve Bank of India (RBI)",
        "tier": "Tier 1 - Official Regulator",
        "authority": 98.0,
        "transparency": 95.0,
        "domain_expertise": 98.0,
        "is_primary": True,
    },
    "sebi.gov.in": {
        "publisher": "Securities and Exchange Board of India (SEBI)",
        "tier": "Tier 1 - Official Regulator",
        "authority": 98.0,
        "transparency": 95.0,
        "domain_expertise": 98.0,
        "is_primary": True,
    },
    "finmin.nic.in": {
        "publisher": "Ministry of Finance, Government of India",
        "tier": "Tier 1 - Official Regulator",
        "authority": 96.0,
        "transparency": 92.0,
        "domain_expertise": 96.0,
        "is_primary": True,
    },
    "incometax.gov.in": {
        "publisher": "Income Tax Department, Government of India",
        "tier": "Tier 1 - Official Regulator",
        "authority": 97.0,
        "transparency": 94.0,
        "domain_expertise": 97.0,
        "is_primary": True,
    },
    "pib.gov.in": {
        "publisher": "Press Information Bureau (PIB Fact Check / GoI)",
        "tier": "Tier 1 - Official Regulator",
        "authority": 94.0,
        "transparency": 92.0,
        "domain_expertise": 90.0,
        "is_primary": True,
    },
    "mospi.gov.in": {
        "publisher": "National Statistical Office (NSO / MoSPI)",
        "tier": "Tier 1 - Official Regulator",
        "authority": 96.0,
        "transparency": 94.0,
        "domain_expertise": 97.0,
        "is_primary": True,
    },
    "irdai.gov.in": {
        "publisher": "Insurance Regulatory and Development Authority of India (IRDAI)",
        "tier": "Tier 1 - Official Regulator",
        "authority": 97.0,
        "transparency": 93.0,
        "domain_expertise": 97.0,
        "is_primary": True,
    },
    "nseindia.com": {
        "publisher": "National Stock Exchange of India (NSE)",
        "tier": "Tier 1 - Official Exchange / Market Infrastructure",
        "authority": 94.0,
        "transparency": 91.0,
        "domain_expertise": 96.0,
        "is_primary": True,
    },
    "bseindia.com": {
        "publisher": "Bombay Stock Exchange (BSE)",
        "tier": "Tier 1 - Official Exchange / Market Infrastructure",
        "authority": 94.0,
        "transparency": 91.0,
        "domain_expertise": 96.0,
        "is_primary": True,
    },
    "imf.org": {
        "publisher": "International Monetary Fund (IMF)",
        "tier": "Tier 2 - Multilateral / Statistical",
        "authority": 95.0,
        "transparency": 94.0,
        "domain_expertise": 97.0,
        "is_primary": True,
    },
    "worldbank.org": {
        "publisher": "World Bank",
        "tier": "Tier 2 - Multilateral / Statistical",
        "authority": 95.0,
        "transparency": 94.0,
        "domain_expertise": 96.0,
        "is_primary": True,
    },
    "oecd.org": {
        "publisher": "Organisation for Economic Co-operation and Development (OECD)",
        "tier": "Tier 2 - Multilateral / Statistical",
        "authority": 93.0,
        "transparency": 92.0,
        "domain_expertise": 95.0,
        "is_primary": True,
    },
    "who.int": {
        "publisher": "World Health Organization (WHO)",
        "tier": "Tier 2 - Multilateral / Statistical",
        "authority": 93.0,
        "transparency": 92.0,
        "domain_expertise": 90.0,
        "is_primary": True,
    },
    "sec.gov": {
        "publisher": "U.S. Securities and Exchange Commission (SEC)",
        "tier": "Tier 1 - Official Regulator",
        "authority": 97.0,
        "transparency": 95.0,
        "domain_expertise": 98.0,
        "is_primary": True,
    },
    "investor.gov": {
        "publisher": "U.S. SEC Investor.gov",
        "tier": "Tier 1 - Official Regulator",
        "authority": 96.0,
        "transparency": 95.0,
        "domain_expertise": 97.0,
        "is_primary": True,
    },
}


def evaluate_source_credibility(
    source_url: str,
    publisher: str,
    publication_date: str,
    is_primary_source: bool = True,
    evidence_quality_hint: float = 85.0,
) -> Tuple[float, str, bool, Dict[str, float]]:
    """
    Score a source across authority, transparency, publication freshness,
    primary vs. secondary reporting, domain expertise, and evidence quality.
    """
    host = (urlparse(source_url).hostname or "").lower().lstrip("www.")
    matched = None
    for domain, meta in AUTHORITATIVE_PUBLISHERS.items():
        if host == domain or host.endswith(f".{domain}"):
            matched = meta
            break

    if matched:
        authority = float(matched["authority"])
        transparency = float(matched["transparency"])
        domain_expertise = float(matched["domain_expertise"])
        tier = str(matched["tier"])
        primary_flag = bool(matched["is_primary"])
    else:
        is_gov_edu = host.endswith((".gov", ".gov.in", ".nic.in", ".edu", ".org"))
        authority = 78.0 if is_gov_edu else 54.0
        transparency = 75.0 if is_gov_edu else 52.0
        domain_expertise = 74.0 if is_gov_edu else 50.0
        tier = "Tier 3 - Reputed / Institutional Press" if is_gov_edu else "Tier 4 - Secondary / Unverified"
        primary_flag = is_primary_source

    primary_score = 96.0 if primary_flag else 62.0
    freshness, is_outdated = _score_freshness(publication_date)
    evidence_quality = float(evidence_quality_hint)

    overall = round(
        authority * 0.28
        + transparency * 0.14
        + freshness * 0.14
        + primary_score * 0.14
        + domain_expertise * 0.16
        + evidence_quality * 0.14,
        1,
    )
    breakdown = {
        "authority": authority,
        "transparency": transparency,
        "freshness": freshness,
        "primary_vs_secondary": primary_score,
        "domain_expertise": domain_expertise,
        "evidence_quality": evidence_quality,
    }
    return overall, tier, is_outdated, breakdown


def _score_freshness(pub_date: str) -> Tuple[float, bool]:
    now_year = datetime.now(timezone.utc).year
    if not pub_date:
        return 55.0, False
    for yr in range(now_year, 1999, -1):
        if str(yr) in pub_date:
            age = now_year - yr
            if age <= 1:
                return 95.0, False
            if age <= 3:
                return 80.0, False
            if age <= 5:
                return 62.0, True
            return 40.0, True
    return 65.0, False

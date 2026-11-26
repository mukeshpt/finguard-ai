from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.models import Investigation, KnowledgeDocument, User


AUTHORITATIVE_KNOWLEDGE_BASE = [
    {
        "title": "SEBI Investment Advisers Regulations & Prohibition on Guaranteed Return Claims",
        "publisher": "Securities and Exchange Board of India (SEBI)",
        "source_url": "https://www.sebi.gov.in/",
        "publication_date": "2025-09-12",
        "jurisdiction": "India",
        "category": "Investment Returns",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 97.4,
        "is_primary_source": True,
        "content": (
            "SEBI regulations strictly prohibit registered and unregistered entities from promising guaranteed, "
            "assured, or risk-free returns on market-linked securities, equities, derivatives, mutual funds, or portfolio management schemes. "
            "Mutual fund investments are subject to market risks, and past performance does not guarantee future returns. "
            "Investors must verify intermediary registration status directly on the SEBI portal and beware of unsolicited Telegram or WhatsApp stock-tip groups."
        ),
        "key_facts": [
            "Guaranteed or assured returns on market-linked securities are prohibited by SEBI.",
            "Past performance is not a guarantee of future investment outcomes.",
            "WhatsApp/Telegram 'sure-shot' tip channels are unauthorized.",
        ],
    },
    {
        "title": "RBI Deposit Insurance Coverage Limit (DICGC ₹5 Lakh Mandate)",
        "publisher": "Reserve Bank of India (RBI)",
        "source_url": "https://www.rbi.org.in/",
        "publication_date": "2025-08-18",
        "jurisdiction": "India",
        "category": "Banking",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 97.8,
        "is_primary_source": True,
        "content": (
            "The Deposit Insurance and Credit Guarantee Corporation (DICGC), a wholly owned subsidiary of the Reserve Bank of India (RBI), "
            "insures eligible bank deposits up to ₹5 lakh (₹500,000) per depositor per bank, inclusive of both principal and accrued interest, "
            "across insured commercial and cooperative banks."
        ),
        "key_facts": [
            "DICGC deposit insurance limit is ₹5 lakh per depositor per bank.",
            "Covers both principal and interest combined up to ₹5 lakh.",
        ],
    },
    {
        "title": "RBI Monetary Policy Framework & Flexible Inflation Targeting (4% ± 2%)",
        "publisher": "Reserve Bank of India (RBI)",
        "source_url": "https://www.rbi.org.in/",
        "publication_date": "2026-02-06",
        "jurisdiction": "India",
        "category": "Inflation",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 97.6,
        "is_primary_source": True,
        "content": (
            "Under the amended Reserve Bank of India Act, 1934, India's Flexible Inflation Targeting framework sets the medium-term "
            "Consumer Price Index (CPI) inflation target at 4 percent with a tolerance band of plus or minus 2 percent (2% to 6%). "
            "Real purchasing-power returns depend on nominal yield adjusted for CPI inflation via the Fisher relation."
        ),
        "key_facts": [
            "RBI official CPI inflation target is 4% +/- 2% (2% to 6% band).",
            "Real returns differ from nominal deposit or bond rates due to inflation.",
        ],
    },
    {
        "title": "India Virtual Digital Asset (Crypto) Taxation — Sections 115BBH & 194S",
        "publisher": "Income Tax Department, Government of India",
        "source_url": "https://www.incometax.gov.in/",
        "publication_date": "2025-07-23",
        "jurisdiction": "India",
        "category": "Cryptocurrency",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 97.2,
        "is_primary_source": True,
        "content": (
            "Under Section 115BBH of the Income Tax Act, 1961, income from the transfer of any Virtual Digital Asset (VDA), including Bitcoin and private cryptocurrencies, "
            "is taxed at a flat 30 percent rate (plus applicable surcharge and cess), without deductions other than cost of acquisition. "
            "Losses from one VDA cannot be set off against other income. Section 194S mandates 1 percent TDS above statutory thresholds. Crypto gains are not tax-free."
        ),
        "key_facts": [
            "Crypto/VDA gains are taxed at flat 30% under Section 115BBH.",
            "1% TDS applies under Section 194S.",
            "Private cryptocurrencies are not legal tender and are not RBI-backed.",
        ],
    },
    {
        "title": "RBI Caution on Private Cryptocurrencies vs. Digital Rupee (CBDC)",
        "publisher": "Reserve Bank of India (RBI)",
        "source_url": "https://www.rbi.org.in/",
        "publication_date": "2025-11-14",
        "jurisdiction": "India",
        "category": "Cryptocurrency",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 97.5,
        "is_primary_source": True,
        "content": (
            "The Reserve Bank of India clarifies that private cryptocurrencies and unbacked tokens are not legal tender in India and are not issued, "
            "approved, or guaranteed by the RBI. Only the sovereign Central Bank Digital Currency (e-Rupee / CBDC) is issued by RBI. "
            "Consumers should exercise caution against unauthorized forex/crypto trading platforms promising guaranteed monthly yields."
        ),
        "key_facts": [
            "Private cryptocurrencies are not legal tender or RBI-approved.",
            "Only the Digital Rupee (e₹) CBDC is issued by RBI.",
        ],
    },
    {
        "title": "RBI Key Fact Statement (KFS) & Digital Lending APR Transparency Mandate",
        "publisher": "Reserve Bank of India (RBI)",
        "source_url": "https://www.rbi.org.in/",
        "publication_date": "2025-10-01",
        "jurisdiction": "India",
        "category": "Loans and Credit",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 97.0,
        "is_primary_source": True,
        "content": (
            "RBI mandates that regulated lenders provide a standardized Key Fact Statement (KFS) disclosing the all-inclusive Annual Percentage Rate (APR) "
            "on a reducing-balance basis before loan execution. Flat interest rates quoted in advertisements significantly understate the true effective APR "
            "because principal declines each month while flat interest is calculated on the original loan amount."
        ),
        "key_facts": [
            "RBI requires Key Fact Statement (KFS) with true Annual Percentage Rate (APR).",
            "Flat interest rates roughly double into effective reducing-balance APR.",
        ],
    },
    {
        "title": "PIB Fact Check Advisory on Viral Government Cash & Aadhaar Loan Hoaxes",
        "publisher": "Press Information Bureau (PIB Fact Check / GoI)",
        "source_url": "https://pib.gov.in/",
        "publication_date": "2026-01-19",
        "jurisdiction": "India",
        "category": "Government Financial Schemes",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 95.8,
        "is_primary_source": True,
        "content": (
            "PIB Fact Check warns citizens against viral WhatsApp and social media messages claiming free government cash transfers, "
            "instant zero-interest Aadhaar-linked handouts, or emergency currency note bans. Official government schemes are notified solely on .gov.in / .nic.in portals "
            "and never require clicking unverified shortened links or paying registration fees via personal UPI."
        ),
        "key_facts": [
            "No authentic government financial scheme collects fees via WhatsApp links or personal UPI.",
            "Verify every central welfare announcement on pib.gov.in.",
        ],
    },
    {
        "title": "RBI Historical Timeline: ₹2000 Banknote Withdrawal (May 2023 Circular — Superseded as 'Breaking')",
        "publisher": "Reserve Bank of India (RBI)",
        "source_url": "https://www.rbi.org.in/",
        "publication_date": "2023-05-19",
        "jurisdiction": "India",
        "category": "Banking",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 94.0,
        "is_primary_source": True,
        "content": (
            "The Reserve Bank of India announced the withdrawal of ₹2000 denomination banknotes from circulation under the Clean Note Policy on May 19, 2023, "
            "while noting that ₹2000 banknotes continue to be legal tender. Claims presenting 2016 demonetization or 2023 banknote circulars as breaking news in 2026 are outdated."
        ),
        "key_facts": [
            "₹2000 banknote withdrawal was announced in May 2023, not newly announced today.",
            "2016 SBN withdrawal events are historical and frequently recycled in hoaxes.",
        ],
    },
    {
        "title": "IRDAI Consumer Guidelines Against Misleading Insurance Return Projections",
        "publisher": "Insurance Regulatory and Development Authority of India (IRDAI)",
        "source_url": "https://www.irdai.gov.in/",
        "publication_date": "2025-06-11",
        "jurisdiction": "India",
        "category": "Insurance",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 96.4,
        "is_primary_source": True,
        "content": (
            "IRDAI requires insurers and intermediaries to separate guaranteed benefits from non-guaranteed bonus or market-linked ULIP projections (typically illustrated at 4% and 8% gross before charges). "
            "Presenting non-guaranteed projections or absolute payouts without annualized IRR/net yield disclosure constitutes mis-selling."
        ),
        "key_facts": [
            "IRDAI mandates separating guaranteed benefits from non-guaranteed illustrations.",
            "Gross 4%/8% illustrations exclude policy administration and mortality charges.",
        ],
    },
    {
        "title": "NSE & BSE Investor Alert on Unauthorized Trading Apps and Pump-and-Dump Channels",
        "publisher": "National Stock Exchange of India (NSE)",
        "source_url": "https://www.nseindia.com/",
        "publication_date": "2026-01-28",
        "jurisdiction": "India",
        "category": "Stock Market",
        "credibility_tier": "Tier 1 - Official Exchange / Market Infrastructure",
        "credibility_score": 95.5,
        "is_primary_source": True,
        "content": (
            "NSE and BSE regularly caution retail investors against fraudulent mobile apps, clone websites, and social media influencers promising fixed daily stock market profits, "
            "discounted institutional IPO allotments, or guaranteed multibagger tips. Always verify broker membership and official UPI handle formats."
        ),
        "key_facts": [
            "Exchanges never authorize fixed daily profit schemes or discounted VIP IPO pools.",
            "Verify registered trading members directly on nseindia.com and bseindia.com.",
        ],
    },
    {
        "title": "U.S. SEC Investor.gov Red Flags of Ponzi Schemes & Guaranteed High-Yield Frauds",
        "publisher": "U.S. SEC Investor.gov",
        "source_url": "https://www.investor.gov/",
        "publication_date": "2025-11-05",
        "jurisdiction": "International",
        "category": "Financial Scams",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 96.9,
        "is_primary_source": True,
        "content": (
            "SEC Investor.gov identifies classic Ponzi and investment fraud hallmarks: high investment returns with little or no risk, "
            "overly consistent monthly returns regardless of market conditions, unregistered investments, secretive trading strategies, and urgency pressure."
        ),
        "key_facts": [
            "High returns with 'no risk' is the primary universal hallmark of investment fraud.",
            "Unregistered sellers and overly consistent monthly yields require immediate scrutiny.",
        ],
    },
    {
        "title": "IMF & World Bank Principles on Compounding, Inflation Erosion, and Financial Literacy",
        "publisher": "International Monetary Fund (IMF)",
        "source_url": "https://www.imf.org/",
        "publication_date": "2025-10-15",
        "jurisdiction": "International",
        "category": "Economy",
        "credibility_tier": "Tier 2 - Multilateral / Statistical",
        "credibility_score": 95.2,
        "is_primary_source": True,
        "content": (
            "IMF and OECD financial literacy standards emphasize three core quantitative principles: compound interest accelerates multi-period growth exponentially, "
            "inflation erodes real purchasing power of nominal yields, and percentage losses require disproportionately larger percentage gains to recover (e.g., a 50% drop requires a 100% gain to break even)."
        ),
        "key_facts": [
            "Percentage gains and losses are asymmetric: -50% followed by +50% results in -25% net loss.",
            "Real return must account for inflation using the Fisher equation.",
        ],
    },
    {
        "title": "OECD Financial Consumer Protection & Misleading Chart Presentation Guidelines",
        "publisher": "Organisation for Economic Co-operation and Development (OECD)",
        "source_url": "https://www.oecd.org/",
        "publication_date": "2025-05-20",
        "jurisdiction": "International",
        "category": "Personal Finance",
        "credibility_tier": "Tier 2 - Multilateral / Statistical",
        "credibility_score": 94.0,
        "is_primary_source": True,
        "content": (
            "OECD financial consumer protection standards highlight that truncated chart axes, cherry-picked time windows, "
            "gross-vs-net omission of fees, and framing cumulative multi-year returns as annual yields distort consumer comprehension."
        ),
        "key_facts": [
            "Truncated Y-axes exaggerate small percentage moves visually.",
            "Cumulative returns must not be misrepresented as annualized CAGR.",
        ],
    },
    {
        "title": "Ministry of Finance Sovereign Small Savings & Public Provident Fund (PPF) Rules",
        "publisher": "Ministry of Finance, Government of India",
        "source_url": "https://finmin.nic.in/",
        "publication_date": "2026-01-05",
        "jurisdiction": "India",
        "category": "Government Financial Schemes",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 96.6,
        "is_primary_source": True,
        "content": (
            "The Ministry of Finance notifies quarterly interest rates and eligibility rules for sovereign Small Savings Schemes including PPF, "
            "Sukanya Samriddhi Yojana, and NSC via official gazette notifications. Sovereign guaranteed rates are reset quarterly and never double funds overnight."
        ),
        "key_facts": [
            "Small savings rates are notified quarterly by the Ministry of Finance.",
            "PPF and Sukanya Samriddhi carry sovereign backing within statutory deposit caps.",
        ],
    },
    {
        "title": "National Statistical Office (NSO / MoSPI) CPI Inflation & GDP Methodology",
        "publisher": "National Statistical Office (NSO / MoSPI)",
        "source_url": "https://www.mospi.gov.in/",
        "publication_date": "2026-02-12",
        "jurisdiction": "India",
        "category": "Inflation",
        "credibility_tier": "Tier 1 - Official Regulator",
        "credibility_score": 96.8,
        "is_primary_source": True,
        "content": (
            "NSO compiles official Consumer Price Index (CPI) inflation and National Accounts GDP statistics for India. "
            "Macroeconomic claims should distinguish real constant-price GDP growth from nominal current-price growth and headline CPI from food-only inflation."
        ),
        "key_facts": [
            "Distinguish real (inflation-adjusted) GDP from nominal GDP.",
            "Official monthly CPI releases are published by NSO / MoSPI.",
        ],
    },
    {
        "title": "BSE Investor Protection Fund & Listed Company Disclosure Verification",
        "publisher": "Bombay Stock Exchange (BSE)",
        "source_url": "https://www.bseindia.com/",
        "publication_date": "2025-12-09",
        "jurisdiction": "India",
        "category": "Stock Market",
        "credibility_tier": "Tier 1 - Official Exchange / Market Infrastructure",
        "credibility_score": 95.3,
        "is_primary_source": True,
        "content": (
            "BSE advises investors to verify corporate announcements, shareholding patterns, and penny-stock surveillance lists (ASM/GSM) directly on bseindia.com "
            "before acting on viral social media buyout or bonus rumors."
        ),
        "key_facts": [
            "Verify corporate actions directly on official exchange filing portals.",
            "Beware of sudden social-media hype in illiquid micro-cap or GSM-listed shares.",
        ],
    },
    {
        "title": "World Bank Global Financial Inclusion & Household Debt Risk Benchmark",
        "publisher": "World Bank",
        "source_url": "https://www.worldbank.org/",
        "publication_date": "2025-09-30",
        "jurisdiction": "International",
        "category": "Loans and Credit",
        "credibility_tier": "Tier 2 - Multilateral / Statistical",
        "credibility_score": 95.4,
        "is_primary_source": True,
        "content": (
            "World Bank financial consumer protection research documents that opaque digital credit pricing, hidden loan fees, "
            "and high-frequency compounding micro-loans trap borrowers when effective APR is obscured behind daily or flat rate quotes."
        ),
        "key_facts": [
            "Compare total cost of credit using all-inclusive APR rather than flat or daily fees.",
        ],
    },
    {
        "title": "WHO Health Financing Guidance on Catastrophic Out-of-Pocket Health Costs & Medical Cover Claims",
        "publisher": "World Health Organization (WHO)",
        "source_url": "https://www.who.int/",
        "publication_date": "2025-08-22",
        "jurisdiction": "International",
        "category": "Insurance",
        "credibility_tier": "Tier 2 - Multilateral / Statistical",
        "credibility_score": 93.8,
        "is_primary_source": True,
        "content": (
            "WHO health-financing reports highlight that catastrophic out-of-pocket medical expenses occur when households rely on inadequate coverage or misleading 'all-disease instant payout' policies "
            "with hidden sub-limits, waiting periods, and co-payment exclusions."
        ),
        "key_facts": [
            "Verify waiting periods, room-rent sub-limits, and exclusions in health insurance policies.",
        ],
    },
]


DEMO_CLAIMS_TO_SEED = [
    {
        "title": "Mixed DICGC + Guaranteed Crypto Pool Forward (WhatsApp)",
        "input_type": "text",
        "content": (
            "Bank deposits in India are insured up to ₹5 lakh by DICGC, and investing in our SEBI-approved crypto pool "
            "guarantees 20% monthly risk-free returns with zero tax in India."
        ),
    },
    {
        "title": "Asymmetric Percentage Gain/Loss Claim (+50% then -50%)",
        "input_type": "text",
        "content": (
            "An investment increased by 50% and then decreased by 50%. Therefore, the investor is back at the original value."
        ),
    },
    {
        "title": "Flat Interest Rate Loan Advertisement (10% Flat)",
        "input_type": "text",
        "content": (
            "Get an instant personal loan at only 10% flat interest rate with no hidden cost, same as a 10% reducing bank loan."
        ),
    },
    {
        "title": "Outdated 2016/2023 Banknote Circular Framed as Breaking News",
        "input_type": "text",
        "content": (
            "Breaking news today: RBI just announced in 2023 that ₹2000 notes are being withdrawn immediately from tomorrow."
        ),
    },
    {
        "title": "Verified RBI Flexible Inflation Targeting Statement",
        "input_type": "text",
        "content": (
            "Under India's monetary policy framework, the RBI inflation target is 4% +/- 2% CPI inflation, and mutual fund investments are subject to market risks."
        ),
    },
]


def seed_knowledge_and_demo_data(db: Session) -> None:
    """Idempotently populate the authoritative RAG corpus and clearly labeled demo benchmark investigations."""
    existing_titles = {row[0] for row in db.query(KnowledgeDocument.title).all()}
    added = False
    for item in AUTHORITATIVE_KNOWLEDGE_BASE:
        if item["title"] in existing_titles:
            continue
        doc = KnowledgeDocument(
            title=item["title"],
            publisher=item["publisher"],
            source_url=item["source_url"],
            publication_date=item["publication_date"],
            jurisdiction=item["jurisdiction"],
            category=item["category"],
            credibility_tier=item["credibility_tier"],
            credibility_score=item["credibility_score"],
            is_primary_source=item["is_primary_source"],
            content=item["content"],
            key_facts_json=item["key_facts"],
        )
        db.add(doc)
        added = True
    if added:
        db.commit()

    settings = get_settings()
    if not settings.enable_demo_seed:
        return

    demo_email = "demo@finguard.ai"
    demo_user = db.query(User).filter(User.email == demo_email).first()
    if not demo_user:
        demo_user = User(
            name="Demo Financial Analyst",
            email=demo_email,
            password_hash=hash_password("DemoAnalyst#2026"),
            role="demo_analyst",
            preferred_ai_provider="heuristic",
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)

    existing_demo_count = db.query(Investigation).filter(Investigation.user_id == demo_user.id).count()
    if existing_demo_count == 0:
        from app.services.analysis.investigator import run_investigation

        for sample in DEMO_CLAIMS_TO_SEED:
            run_investigation(
                db=db,
                user=demo_user,
                input_type=sample["input_type"],
                original_content=sample["content"],
                extracted_text=sample["content"],
                extraction_metadata={"input_channel": "demo_seed", "char_count": len(sample["content"])},
                title=sample["title"],
                ai_provider_override="heuristic",
                is_demo=True,
            )

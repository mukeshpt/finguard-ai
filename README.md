# Financial Misinformation Debugger (FinGuard AI)

> **"Don't just tell users whether a financial claim is misleading. Show them WHY, HOW, and WHAT THE EVIDENCE SAYS."**

FinGuard AI is a full-stack financial misinformation investigation platform built with **React + TypeScript + Vite + Tailwind CSS + Recharts** on the frontend and **FastAPI + SQLAlchemy + Python RAG + Deterministic Financial Math + RapidOCR + ReportLab** on the backend.

Instead of returning a single binary red/green verdict, FinGuard AI decomposes submissions into atomic claims and annotates **exact sub-phrases** (`ClaimSpan`s) inside the claim — highlighting which specific parts are **Accurate**, **Inaccurate**, **Misleading**, **Outdated**, or **Unsupported**, and linking each segment directly to deterministic Python arithmetic proofs and Tier-1/Tier-2 regulatory evidence (RBI, SEBI, Ministry of Finance, PIB, IRDAI, NSE, Income Tax Dept, IMF, World Bank, OECD, SEC).

---

## Key Modules Implemented

1. **Multimodal Claim Analyzer (`backend/app/services/ingestion/`)**
   - **Text Claims**: Plain text, WhatsApp forwards, headlines, investment pitches.
   - **URL Articles**: SSRF-protected HTTP fetcher + BeautifulSoup extractor (headline, publisher, publish date, body text) with prompt-injection neutralization.
   - **Screenshot OCR**: Local `RapidOCR` (ONNX) + Pillow image preprocessing + chart truncated-axis heuristics + optional Gemini Vision fallback.
   - **PDF & Text Documents**: `pypdf` page-by-page extraction + UTF-8/CSV document parser with magic-byte & size validation.
   - **Video Transcripts**: Public YouTube URL transcript extraction via `youtube-transcript-api` (explicitly reports unavailable captions/offline errors when inaccessible).
2. **Granular Span Attribution & AI Reasoning (`backend/app/services/analysis/` & `ai/`)**
   - Provider-independent AI layer supporting **Google Gemini (`google-genai`)**, **OpenAI (`openai`)**, and an explicitly labeled **Deterministic Math + Local Regulatory RAG Mode** when no external LLM key is configured.
   - Distinguishes between `Verified`, `Partially True`, `Misleading`, `Factually False`, `Outdated`, `Unsupported`, `Insufficient Evidence`, and `Satirical or Opinion-Based`.
   - Never classifies a claim as false solely because evidence was not found.
3. **Deterministic Financial Math Verifier (`math_verifier.py`)**
   - Sequential percentage compounding (`+50% then -50% = -25%`, not break-even)
   - Periodic return annualization (monthly/weekly/daily promises -> APY)
   - Capital doubling/tripling implied CAGR
   - Absolute multi-year return vs. annualized CAGR
   - Fisher equation nominal vs. inflation-adjusted real return
   - Flat interest rate vs. effective reducing-balance APR solver
4. **RAG Evidence & Source Credibility Intelligence (`rag_pipeline.py`, `source_intelligence.py`)**
   - Document chunking, TF-IDF cosine-similarity retrieval (`scikit-learn`), optional live search integration (`SEARCH_PROVIDER=tavily`), and 6-factor source credibility scoring (Authority, Transparency, Freshness, Primary vs. Secondary, Domain Expertise, Evidence Quality).
5. **13-Section Investigation Reports & PDF Export (`report_builder.py`, `pdf_exporter.py`)**
   - Separates Factual Record, Deterministic Math, Retrieved Evidence, AI Assessment, and Advisory Disclaimer.
   - Exports downloadable **PDF (`reportlab`)**, **Markdown**, and **JSON**, plus optional shareable read-only report links.
6. **Authentication & Security (`core/security.py`, `core/rate_limit.py`)**
   - Salted `scrypt` password hashing, HMAC-SHA256 JWTs, server-side session revocation on logout, strict private investigation ownership, SSRF private-IP blocking, upload magic-byte verification, and sliding-window rate limiting.

---

## Project Structure

```text
finguard-ai/
├── README.md
├── .env.example
├── docker-compose.yml
├── docs/
│   ├── API.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   └── DEPLOYMENT.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── core/          # Settings, scrypt + JWT security, sliding-window rate limiter
│   │   ├── db/            # SQLAlchemy models, session factory (PostgreSQL/SQLite), RAG & demo seed
│   │   ├── schemas/       # Pydantic v2 request/response schemas
│   │   ├── services/
│   │   │   ├── ingestion/ # Text, SSRF-safe URL/YouTube, RapidOCR, pypdf, prompt-injection sanitizer
│   │   │   ├── analysis/  # Claim extractor, Python math verifier, manipulation detector, RAG, span builder
│   │   │   ├── ai/        # Provider-independent AIProvider (Gemini, OpenAI, HeuristicRAG)
│   │   │   └── reports/   # 13-section builder + ReportLab PDF generator
│   │   └── api/routes/    # Auth, Investigations, Reports, Evidence Explorer, Dashboard, System
│   └── tests/             # Pytest unit, security, multimodal, and end-to-end tests
└── frontend/
    ├── Dockerfile
    ├── package.json
    └── src/
        ├── components/    # ClaimAnnotator, MathProofCard, EvidenceCard, ReportViewer, AppShell
        ├── contexts/      # Auth & system capabilities context
        ├── lib/           # API client & accessible verdict/span helpers
        └── pages/         # All 12+ routes (Landing, Auth, Dashboard, Analyzer, Results, History, etc.)
```

---

## Local Setup & Running Instructions

### 1. Environment Configuration
Copy `.env.example` to `.env` in the project root (or `backend/.env`):
```bash
cp .env.example .env
```
By default, FinGuard AI runs out-of-the-box with zero paid credentials using SQLite (`sqlite:///./finguard_ai.db`) and **Deterministic Math + Local Regulatory RAG Mode** (clearly disclosed in UI banners and API responses).

To enable live LLM synthesis or PostgreSQL:
- Set `GEMINI_API_KEY=...` or `OPENAI_API_KEY=...`
- Set `DATABASE_URL=postgresql+psycopg2://finguard:finguard_dev_password@localhost:5432/finguard_ai`
- Optionally set `SEARCH_PROVIDER=tavily` and `TAVILY_API_KEY=...` for live web augmentation.

### 2. Run Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs will be available at `http://localhost:8000/docs`.

### 3. Run Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.
You can register a new private account or click **"Sign In as Demo Analyst"** on `/auth` to explore pre-seeded benchmark cases.

---

## Testing Instructions

### Backend Tests (`pytest`)
```bash
cd backend
python -m pytest tests -v
```
Tests cover:
- User registration, login, server-side logout session revocation
- Cross-user private investigation isolation & SSRF URL blocking
- Spoofed upload rejection & HTML prompt-injection neutralization
- Deterministic Python financial math (`+50%/-50%`, `+100%/-50%`, APY, doubling CAGR, flat vs. reducing loan APR)
- Source credibility rubric hierarchy
- Claim verdict calibration across true, false, mixed accurate+inaccurate, outdated, opinion, and insufficient-evidence scenarios
- Real PNG image OCR (`RapidOCR`), real PDF parsing (`pypdf`), ReportLab PDF export, Markdown/JSON export, and shareable links.

### Frontend Build & Type Check
```bash
cd frontend
npm run build
```

---

## Disclaimer
FinGuard AI provides informational and analytical assistance. Its assessments may contain errors and should not be treated as financial, investment, tax, or legal advice. Always independently verify important financial information using authoritative sources.

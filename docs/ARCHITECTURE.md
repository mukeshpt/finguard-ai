# FinGuard AI — System Architecture

## High-Level Pipeline
1. **Multimodal Ingestion & Hardening (`app/services/ingestion/`)**
   - Plain text, URLs (`httpx` + `BeautifulSoup` with SSRF private-IP rejection), YouTube URLs (`youtube-transcript-api`), images (`RapidOCR` + `Pillow`), and PDFs/docs (`pypdf`).
   - All external inputs are scrubbed of control characters and prompt-injection patterns (`sanitizer.py`).
2. **Claim Decomposition & Entities (`claim_extractor.py`)**
   - Splits compound paragraphs into atomic financial statements, assigns one of 13 financial domains, and extracts numbers, percentages, currencies, dates, and regulatory bodies.
3. **Deterministic Financial Verification (`math_verifier.py`)**
   - Performs exact Python calculations for sequential percentage changes, periodic return APY, doubling CAGR, cumulative vs. annualized CAGR, Fisher real return, and flat-to-reducing loan APR.
4. **RAG Evidence & Credibility Scoring (`rag_pipeline.py`, `source_intelligence.py`)**
   - Chunks curated Tier-1/Tier-2 regulatory documents (plus optional Tavily live search when configured), embeds via TF-IDF n-grams, ranks via cosine similarity + domain alignment, classifies stance (`supporting`, `contradicting`, `contextual`), and scores credibility across 6 weighted dimensions.
5. **AI Reasoning & Granular Span Attribution (`ai/`, `span_builder.py`)**
   - Provider-independent `AIProvider` interface (`GeminiAIProvider`, `OpenAIProvider`, `HeuristicRAGProvider`).
   - Maps exact substrings `[start_char, end_char]` inside each claim to `verified`, `inaccurate`, `misleading`, `outdated`, `unsupported`, `context_missing`, or `opinion`, linking each phrase to specific evidence IDs and math proof IDs.
6. **Structured Report & PDF Generation (`report_builder.py`, `pdf_exporter.py`)**
   - Produces a 13-section dossier explicitly separating factual records, deterministic math, retrieved evidence, and analytical assessment, exportable to PDF, Markdown, and JSON.

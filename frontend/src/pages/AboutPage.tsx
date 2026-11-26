import { Calculator, Database, Layers, ShieldCheck } from 'lucide-react';
import { AppShell } from '@/components/layout/AppShell';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card';

export function AboutPage() {
  return (
    <AppShell>
      <div className="mx-auto max-w-4xl space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">About &amp; How FinGuard AI Works</h1>
          <p className="text-sm text-slate-500">
            Architecture, Retrieval-Augmented Generation (RAG), deterministic financial calculations, and reliability guardrails.
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Layers className="h-5 w-5 text-blue-600" /> Core Philosophy
            </CardTitle>
          </CardHeader>
          <CardContent className="text-sm leading-relaxed text-slate-700 space-y-2">
            <p>
              <strong>“Don’t just tell users whether a financial claim is misleading. Show them WHY, HOW, and WHAT THE EVIDENCE SAYS.”</strong>
            </p>
            <p>
              Instead of outputting an opaque red/green badge, FinGuard AI splits financial submissions into atomic statements and annotates exact sub-clauses inside the claim — highlighting which parts are accurate, which parts fail mathematical checks or contradict Tier-1 regulators, and which exact sources support each finding.
            </p>
          </CardContent>
        </Card>

        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Database className="h-4 w-4 text-emerald-600" /> RAG Verification Pipeline
              </CardTitle>
            </CardHeader>
            <CardContent className="text-xs leading-relaxed text-slate-600 space-y-1.5">
              <p>1. Input Ingestion &amp; Sanitization (Text, SSRF-safe URLs, RapidOCR images, pypdf PDFs, YouTube transcripts)</p>
              <p>2. Claim Decomposition &amp; Entity Extraction (numbers, percentages, currencies, dates, regulators)</p>
              <p>3. Document Chunking &amp; TF-IDF Cosine Embedding Retrieval over RBI, SEBI, MoF, PIB, IRDAI, IMF, World Bank, OECD, SEC docs</p>
              <p>4. Credibility Scoring across Authority, Transparency, Freshness, Primary Origin, Expertise &amp; Evidence Quality</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Calculator className="h-4 w-4 text-blue-600" /> Deterministic Math Verification
              </CardTitle>
            </CardHeader>
            <CardContent className="text-xs leading-relaxed text-slate-600 space-y-1.5">
              <p>• Sequential Percentage Compounding (proves +50% then -50% = -25% net loss)</p>
              <p>• Periodic Yield Annualization (APY compounding on daily/weekly/monthly profit promises)</p>
              <p>• Doubling Time Implied CAGR check &amp; Absolute vs. Annualized CAGR</p>
              <p>• Flat-to-Reducing Balance Loan APR solver &amp; Fisher real inflation-adjusted return</p>
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <ShieldCheck className="h-4 w-4 text-slate-800" /> AI Guardrails &amp; Epistemic Honesty
            </CardTitle>
          </CardHeader>
          <CardContent className="text-xs leading-relaxed text-slate-600 space-y-1.5">
            <p>• Never fabricates citations, URLs, circular IDs, or statistics.</p>
            <p>• Never classifies a claim as Factually False merely because supporting evidence was unavailable (uses Insufficient Evidence or Unsupported).</p>
            <p>• Distinguishes legitimate high-risk investments from fraudulent guaranteed-return scams.</p>
            <p>• Explicitly discloses when external LLM API keys or live web search providers are not configured.</p>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}

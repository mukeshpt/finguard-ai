import { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Calculator,
  CheckCircle2,
  Database,
  FileSearch,
  Lock,
  Scale,
  Search,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import { api } from '@/lib/api';
import { Button } from '@/components/ui/Button';
import { ClaimAnnotator } from '@/components/investigation/ClaimAnnotator';
import { VerdictBadge } from '@/components/investigation/VerdictBadge';
import type { ClaimSpan, EvidenceItem, MathCheck } from '@/types';

const LANDING_PRESETS = [
  {
    label: 'Mixed Claim (DICGC + Crypto Pool)',
    text: 'Bank deposits in India are insured up to ₹5 lakh by DICGC, and investing in our SEBI-approved crypto pool guarantees 20% monthly risk-free returns with zero tax.',
  },
  {
    label: 'Percentage Math Trap (+50% / -50%)',
    text: 'An investment increased by 50% and then decreased by 50%. Therefore, the investor is back at the original value.',
  },
  {
    label: 'Outdated Circular Urgent Forward',
    text: 'Breaking news today: RBI just announced in 2023 that ₹2000 notes are being withdrawn immediately from tomorrow.',
  },
];

export function LandingPage() {
  const [previewText, setPreviewText] = useState(LANDING_PRESETS[0].text);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [previewResult, setPreviewResult] = useState<{
    analysis_mode: string;
    limitations: string[];
    claims: Array<{
      claim_text: string;
      category: string;
      verdict: string;
      confidence_score: number;
      explanation: string;
      what_is_accurate?: string | null;
      what_is_inaccurate?: string | null;
      spans: ClaimSpan[];
      math_checks: MathCheck[];
      evidence: EvidenceItem[];
    }>;
  } | null>(null);

  const runPreview = async (inputText?: string) => {
    const target = inputText ?? previewText;
    setLoading(true);
    setError(null);
    try {
      const res = await api.previewAnalyze(target);
      setPreviewResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to reach FinGuard API');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Navigation */}
      <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-navy-950/95 backdrop-blur text-white">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6">
          <Link to="/" className="flex items-center gap-2.5 font-semibold tracking-tight">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-600">
              <ShieldCheck className="h-4 w-4 text-white" />
            </span>
            <span className="text-base">FinGuard AI</span>
          </Link>
          <nav className="hidden items-center gap-6 text-sm text-slate-300 md:flex">
            <a href="#preview" className="hover:text-white">Live Preview</a>
            <a href="#how-it-works" className="hover:text-white">How It Works</a>
            <a href="#features" className="hover:text-white">Capabilities</a>
            <Link to="/evidence" className="hover:text-white">Evidence Registry</Link>
            <Link to="/about" className="hover:text-white">Guardrails</Link>
          </nav>
          <div className="flex items-center gap-2.5">
            <Link to="/auth">
              <Button variant="ghost" size="sm" className="text-slate-200 hover:bg-slate-800 hover:text-white">
                Sign in
              </Button>
            </Link>
            <Link to="/analyzer">
              <Button variant="primary" size="sm">
                Analyze a Financial Claim
              </Button>
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-navy-950 text-white border-b border-slate-800">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(37,99,235,0.22),transparent_50%)]" />
        <div className="relative mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:py-22">
          <div className="grid gap-12 lg:grid-cols-12 lg:items-center">
            <div className="space-y-6 lg:col-span-7">
              <div className="inline-flex items-center gap-2 rounded-full border border-blue-500/30 bg-blue-500/10 px-3 py-1 text-xs font-medium text-blue-300">
                <Scale className="h-3.5 w-3.5" />
                Evidence-Grounded Financial Forensics • Not Binary Guesswork
              </div>
              <h1 className="text-3xl font-bold tracking-tight sm:text-5xl lg:leading-[1.12]">
                Debug Suspicious Financial Claims.{' '}
                <span className="text-blue-400">Pinpoint What Is Accurate vs. False.</span>
              </h1>
              <p className="max-w-2xl text-base leading-relaxed text-slate-300 sm:text-lg">
                FinGuard AI decomposes WhatsApp forwards, financial news URLs, investment screenshots, PDFs, and video transcripts into verifiable statements — linking every accurate or inaccurate fragment to deterministic Python calculations and Tier-1 regulatory sources (RBI, SEBI, MoF, IMF, SEC).
              </p>
              <div className="flex flex-wrap items-center gap-3 pt-2">
                <Link to="/analyzer">
                  <Button variant="primary" size="lg" className="gap-2">
                    Analyze a Financial Claim
                    <ArrowRight className="h-4 w-4" />
                  </Button>
                </Link>
                <Link to="/dashboard">
                  <Button
                    variant="outline"
                    size="lg"
                    className="border-slate-700 bg-slate-900 text-slate-100 hover:bg-slate-800"
                  >
                    Explore Intelligence Dashboard
                  </Button>
                </Link>
              </div>
              <p className="text-xs text-slate-400">
                Informational &amp; analytical verification tool — never provides personalized financial advice or fabricated citations.
              </p>
            </div>

            {/* Hero Claim Anatomy Snapshot Card */}
            <div className="lg:col-span-5">
              <div className="rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-2xl space-y-4">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <span className="text-xs font-mono uppercase tracking-wider text-slate-400">
                    Granular Span Attribution
                  </span>
                  <span className="rounded-full bg-amber-500/15 border border-amber-500/30 px-2.5 py-0.5 text-[11px] font-semibold text-amber-300">
                    Partially True / Misleading
                  </span>
                </div>
                <div className="rounded-lg bg-slate-950/70 p-3.5 text-sm leading-7 text-slate-200 border border-slate-800">
                  <span className="rounded bg-emerald-500/20 px-1 text-emerald-200 border-b border-emerald-400">
                    ✓ Bank deposits insured up to ₹5L by DICGC
                  </span>
                  {', and '}
                  <span className="rounded bg-rose-500/20 px-1 text-rose-200 border-b border-rose-400">
                    ✕ SEBI-approved crypto pool guarantees 20% monthly
                  </span>{' '}
                  <span className="rounded bg-rose-500/20 px-1 text-rose-200 border-b border-rose-400">
                    ✕ with zero tax
                  </span>
                  .
                </div>
                <div className="space-y-2 text-xs">
                  <div className="flex items-start gap-2 rounded-lg bg-emerald-950/40 p-2.5 border border-emerald-900/50">
                    <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
                    <span className="text-slate-300">
                      <strong className="text-emerald-300">Verified:</strong> RBI/DICGC covers up to ₹5 lakh per depositor per bank.
                    </span>
                  </div>
                  <div className="flex items-start gap-2 rounded-lg bg-rose-950/40 p-2.5 border border-rose-900/50">
                    <ShieldAlert className="h-4 w-4 text-rose-400 shrink-0 mt-0.5" />
                    <span className="text-slate-300">
                      <strong className="text-rose-300">Inaccurate:</strong> 20%/mo = <code className="font-mono text-rose-200">791.61% APY</code>; Income Tax Sec 115BBH levies 30% tax on VDAs.
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Interactive Product Preview */}
      <section id="preview" className="mx-auto max-w-7xl px-4 py-14 sm:px-6">
        <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="text-xs font-semibold uppercase tracking-wider text-blue-600">
              Live Interactive Debugger Preview
            </span>
            <h2 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">
              Test a Claim Right Here — See Exactly Which Parts Fail
            </h2>
          </div>
          <div className="flex flex-wrap gap-2">
            {LANDING_PRESETS.map((preset) => (
              <button
                key={preset.label}
                type="button"
                onClick={() => {
                  setPreviewText(preset.text);
                  runPreview(preset.text);
                }}
                className="rounded-full border border-slate-300 bg-white px-3 py-1 text-xs font-medium text-slate-700 hover:border-blue-500 hover:text-blue-700"
              >
                {preset.label}
              </button>
            ))}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-5">
          <div className="flex flex-col gap-3 sm:flex-row">
            <textarea
              value={previewText}
              onChange={(e) => setPreviewText(e.target.value)}
              rows={3}
              className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-600/20"
              placeholder="Paste any financial claim, WhatsApp forward, or return calculation..."
            />
            <Button
              variant="primary"
              size="lg"
              onClick={() => runPreview()}
              disabled={loading || previewText.trim().length < 5}
              className="sm:self-end"
            >
              <Sparkles className="h-4 w-4" />
              {loading ? 'Investigating...' : 'Run Live Inspection'}
            </Button>
          </div>

          {error && (
            <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs text-rose-800">
              {error}
            </div>
          )}

          {previewResult && previewResult.claims[0] && (
            <div className="space-y-4 border-t border-slate-200 pt-5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <VerdictBadge
                    verdict={previewResult.claims[0].verdict}
                    confidence={previewResult.claims[0].confidence_score}
                  />
                  <span className="rounded bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
                    Domain: {previewResult.claims[0].category}
                  </span>
                </div>
                <span className="font-mono text-[11px] text-slate-500">
                  Engine: {previewResult.analysis_mode}
                </span>
              </div>

              <ClaimAnnotator
                claimText={previewResult.claims[0].claim_text}
                spans={previewResult.claims[0].spans}
                evidence={previewResult.claims[0].evidence}
                mathChecks={previewResult.claims[0].math_checks}
                whatIsAccurate={previewResult.claims[0].what_is_accurate}
                whatIsInaccurate={previewResult.claims[0].what_is_inaccurate}
              />
            </div>
          )}
        </div>
      </section>

      {/* How It Works (RAG + Math Pipeline) */}
      <section id="how-it-works" className="border-y border-slate-200 bg-white py-14">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="max-w-2xl">
            <span className="text-xs font-semibold uppercase tracking-wider text-blue-600">
              Verification Architecture
            </span>
            <h2 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">
              How FinGuard AI Investigates Every Submission
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              Retrieved evidence, Python arithmetic, and analytical synthesis are strictly isolated so untrusted inputs never override verification guardrails.
            </p>
          </div>

          <div className="mt-8 grid gap-4 md:grid-cols-4">
            {[
              {
                step: '01',
                title: 'Multimodal Extraction',
                desc: 'Sanitizes pasted text, scrapes public articles, runs local RapidOCR on screenshots, parses PDFs, and fetches YouTube captions.',
                icon: FileSearch,
              },
              {
                step: '02',
                title: 'Claim Decomposition',
                desc: 'Splits compound statements into atomic claims, tags entities/dates/currencies, and classifies across 13 financial domains.',
                icon: Search,
              },
              {
                step: '03',
                title: 'RAG + Python Math',
                desc: 'Chunks & embeds authoritative RBI/SEBI/MoF/IMF/SEC docs via TF-IDF cosine similarity while Python verifies CAGR, APY, APR & percentages.',
                icon: Calculator,
              },
              {
                step: '04',
                title: 'Span-Level Verdict',
                desc: 'Annotates exact accurate vs. inaccurate phrases, scores source credibility across 6 dimensions, and exports a 13-section PDF report.',
                icon: Database,
              },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.step} className="rounded-xl border border-slate-200 bg-slate-50/70 p-5 space-y-2.5">
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-xs font-bold text-blue-600">STEP {item.step}</span>
                    <Icon className="h-4 w-4 text-slate-600" />
                  </div>
                  <h3 className="font-semibold text-slate-900">{item.title}</h3>
                  <p className="text-xs leading-relaxed text-slate-600">{item.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Key Features & Guardrails */}
      <section id="features" className="mx-auto max-w-7xl px-4 py-14 sm:px-6">
        <div className="grid gap-6 md:grid-cols-3">
          <div className="rounded-xl border border-slate-200 bg-white p-6 space-y-2">
            <Calculator className="h-5 w-5 text-blue-600" />
            <h3 className="font-semibold text-slate-900">Deterministic Financial Math</h3>
            <p className="text-xs leading-relaxed text-slate-600">
              Python computes exact sequential percentage compounding (+50%/-50% = -25%), APY annualization, flat-to-reducing APR conversion, and Fisher inflation-adjusted real returns.
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-6 space-y-2">
            <ShieldCheck className="h-5 w-5 text-emerald-600" />
            <h3 className="font-semibold text-slate-900">No Fabricated Evidence</h3>
            <p className="text-xs leading-relaxed text-slate-600">
              Every citation is grounded in indexed Tier-1/Tier-2 regulatory records or explicitly flagged when live search is disabled or verification is incomplete.
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-6 space-y-2">
            <Lock className="h-5 w-5 text-slate-800" />
            <h3 className="font-semibold text-slate-900">Untrusted-Input Security</h3>
            <p className="text-xs leading-relaxed text-slate-600">
              SSRF private-IP blocking on URLs, magic-byte file verification, prompt-injection stripping, scrypt password hashing, and private user-isolated investigation histories.
            </p>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-8 text-xs text-slate-500">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <span className="font-semibold text-slate-800">FinGuard AI — Financial Misinformation Debugger</span>
            <div className="flex gap-5">
              <Link to="/auth" className="hover:text-slate-900">Sign In</Link>
              <Link to="/analyzer" className="hover:text-slate-900">Claim Analyzer</Link>
              <Link to="/evidence" className="hover:text-slate-900">Evidence Explorer</Link>
              <Link to="/privacy" className="hover:text-slate-900">Privacy Policy</Link>
            </div>
          </div>
          <p className="leading-relaxed">
            FinGuard AI provides informational and analytical assistance. Its assessments may contain errors and should not be treated as financial, investment, tax, or legal advice. Always independently verify important financial information using authoritative sources.
          </p>
        </div>
      </footer>
    </div>
  );
}

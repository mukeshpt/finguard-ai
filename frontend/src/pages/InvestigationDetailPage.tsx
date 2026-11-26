import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  Bookmark,
  BookmarkCheck,
  FileText,
  Info,
  Trash2,
} from 'lucide-react';
import { api } from '@/lib/api';
import { cn, formatDate } from '@/lib/utils';
import { AppShell } from '@/components/layout/AppShell';
import { Button } from '@/components/ui/Button';
import { ClaimAnnotator } from '@/components/investigation/ClaimAnnotator';
import { EvidenceCard } from '@/components/investigation/EvidenceCard';
import { ManipulationPanel } from '@/components/investigation/ManipulationPanel';
import { MathProofCard } from '@/components/investigation/MathProofCard';
import { ReportViewer } from '@/components/investigation/ReportViewer';
import { VerdictBadge } from '@/components/investigation/VerdictBadge';
import type { InvestigationDetail, InvestigationReport } from '@/types';

export function InvestigationDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [detail, setDetail] = useState<InvestigationDetail | null>(null);
  const [report, setReport] = useState<InvestigationReport | null>(null);
  const [activeTab, setActiveTab] = useState<'overview' | 'report'>('overview');
  const [highlightedEvId, setHighlightedEvId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    Promise.all([
      api.getInvestigation(id),
      api.getReport(id).catch(() => null),
    ])
      .then(([inv, rep]) => {
        setDetail(inv);
        setReport(rep);
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Unable to load investigation'))
      .finally(() => setLoading(false));
  }, [id]);

  const handleToggleSave = async () => {
    if (!detail || detail.is_demo) return;
    const res = await api.toggleSaveInvestigation(detail.id);
    setDetail({ ...detail, is_saved: res.is_saved });
  };

  const handleDelete = async () => {
    if (!detail || detail.is_demo) return;
    if (!window.confirm('Permanently delete this investigation and its report?')) return;
    await api.deleteInvestigation(detail.id);
    navigate('/history');
  };

  const scrollToEvidence = (evId: string) => {
    setHighlightedEvId(evId);
    const el = document.getElementById(`evidence-${evId}`);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Link to="/history" className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900">
            <ArrowLeft className="h-4 w-4" /> Back to History
          </Link>
          {detail && !detail.is_demo && (
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm" onClick={handleToggleSave}>
                {detail.is_saved ? (
                  <>
                    <BookmarkCheck className="h-4 w-4 text-blue-600" /> Saved
                  </>
                ) : (
                  <>
                    <Bookmark className="h-4 w-4" /> Save Report
                  </>
                )}
              </Button>
              <Button variant="outline" size="sm" onClick={handleDelete} className="text-rose-600 hover:bg-rose-50">
                <Trash2 className="h-4 w-4" /> Delete
              </Button>
            </div>
          )}
        </div>

        {loading && <div className="text-sm text-slate-500">Loading investigation results...</div>}
        {error && (
          <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">{error}</div>
        )}

        {detail && (
          <>
            {/* Top Investigation Banner */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm space-y-4">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div className="space-y-1.5">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-[11px] uppercase text-slate-700">
                      {detail.input_type}
                    </span>
                    {detail.is_demo && (
                      <span className="rounded bg-amber-100 px-2 py-0.5 text-[11px] font-semibold text-amber-800">
                        DEMO BENCHMARK
                      </span>
                    )}
                    <span className="text-xs text-slate-500">{formatDate(detail.created_at)}</span>
                  </div>
                  <h1 className="text-xl font-bold tracking-tight text-slate-900 sm:text-2xl">
                    {detail.title}
                  </h1>
                </div>

                <div className="flex flex-col items-end gap-1">
                  <VerdictBadge verdict={detail.overall_verdict} confidence={detail.confidence_score} size="lg" />
                  <span className="text-[11px] text-slate-500">
                    Confidence: {detail.confidence_label} • Engine: <code className="font-mono">{detail.analysis_mode}</code>
                  </span>
                </div>
              </div>

              {detail.limitations.length > 0 && (
                <div className="rounded-xl border border-blue-200 bg-blue-50/70 p-3.5 text-xs text-blue-950 space-y-1">
                  <div className="flex items-center gap-1.5 font-semibold">
                    <Info className="h-3.5 w-3.5 text-blue-700" /> Transparency &amp; Verification Scope Disclosures
                  </div>
                  <ul className="list-disc pl-5 space-y-0.5">
                    {detail.limitations.map((lim, i) => (
                      <li key={i}>{lim}</li>
                    ))}
                  </ul>
                </div>
              )}

              {/* View Switcher */}
              <div className="flex gap-2 border-t border-slate-100 pt-4">
                <button
                  type="button"
                  onClick={() => setActiveTab('overview')}
                  className={cn(
                    'rounded-lg px-3.5 py-1.5 text-xs font-semibold transition-colors',
                    activeTab === 'overview' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                  )}
                >
                  Part-by-Part Investigation ({detail.claims.length} Claims)
                </button>
                <button
                  type="button"
                  onClick={() => setActiveTab('report')}
                  className={cn(
                    'inline-flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-semibold transition-colors',
                    activeTab === 'report' ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                  )}
                >
                  <FileText className="h-3.5 w-3.5" /> Full 13-Section Report &amp; PDF Export
                </button>
              </div>
            </div>

            {activeTab === 'overview' ? (
              <div className="space-y-8">
                {detail.claims.map((claim, idx) => (
                  <section key={claim.id} className="space-y-5 rounded-2xl border border-slate-200 bg-slate-50/60 p-5 sm:p-6">
                    <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 pb-3">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="font-mono text-xs font-bold text-slate-500">CLAIM #{idx + 1}</span>
                        <span className="rounded-full bg-white border border-slate-200 px-2.5 py-0.5 text-xs font-medium text-slate-700">
                          {claim.category}
                        </span>
                      </div>
                      <VerdictBadge verdict={claim.verdict} confidence={claim.confidence_score} />
                    </div>

                    {/* Interactive Granular Claim Span Breakdown */}
                    <ClaimAnnotator
                      claimText={claim.claim_text}
                      spans={claim.spans}
                      evidence={claim.evidence}
                      mathChecks={claim.math_checks}
                      whatIsAccurate={claim.what_is_accurate}
                      whatIsInaccurate={claim.what_is_inaccurate}
                      missingContext={claim.missing_context}
                      onSelectEvidence={scrollToEvidence}
                    />

                    {/* Extracted Entities */}
                    {(claim.entities.percentages.length > 0 ||
                      claim.entities.currencies.length > 0 ||
                      claim.entities.dates.length > 0 ||
                      claim.entities.organizations.length > 0) && (
                      <div className="flex flex-wrap items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-3 text-xs">
                        <span className="font-semibold text-slate-600 mr-1">Extracted Signals:</span>
                        {claim.entities.percentages.map((p) => (
                          <span key={p} className="rounded bg-blue-50 px-2 py-0.5 font-mono text-blue-800">{p}</span>
                        ))}
                        {claim.entities.currencies.map((c) => (
                          <span key={c} className="rounded bg-emerald-50 px-2 py-0.5 font-mono text-emerald-800">{c}</span>
                        ))}
                        {claim.entities.dates.map((d) => (
                          <span key={d} className="rounded bg-amber-50 px-2 py-0.5 font-mono text-amber-800">{d}</span>
                        ))}
                        {claim.entities.organizations.map((o) => (
                          <span key={o} className="rounded bg-slate-100 px-2 py-0.5 font-medium text-slate-700">{o}</span>
                        ))}
                      </div>
                    )}

                    {/* Deterministic Python Mathematical Checks */}
                    {claim.math_checks.length > 0 && (
                      <div className="space-y-3">
                        <h4 className="text-sm font-semibold text-slate-900">
                          Deterministic Python Numerical Verification
                        </h4>
                        <div className="grid gap-3">
                          {claim.math_checks.map((mc) => (
                            <MathProofCard key={mc.id} check={mc} />
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Manipulation Detector */}
                    <div className="space-y-3">
                      <h4 className="text-sm font-semibold text-slate-900">
                        Financial Misinformation &amp; Manipulation Indicators
                      </h4>
                      <ManipulationPanel flags={claim.manipulation_flags} />
                    </div>

                    {/* Retrieved Evidence */}
                    <div className="space-y-3">
                      <h4 className="text-sm font-semibold text-slate-900">
                        Retrieved Authoritative Evidence ({claim.evidence.length})
                      </h4>
                      <div className="grid gap-3 md:grid-cols-2">
                        {claim.evidence.map((ev) => (
                          <EvidenceCard
                            key={ev.id}
                            item={ev}
                            highlighted={highlightedEvId === ev.id}
                          />
                        ))}
                      </div>
                    </div>
                  </section>
                ))}
              </div>
            ) : report ? (
              <ReportViewer report={report} />
            ) : (
              <div className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-600">
                Report document is unavailable for this investigation.
              </div>
            )}
          </>
        )}
      </div>
    </AppShell>
  );
}

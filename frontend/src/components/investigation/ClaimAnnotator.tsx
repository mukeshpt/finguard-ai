import React, { useMemo, useState } from 'react';
import {
  AlertTriangle,
  Calculator,
  CheckCircle2,
  Clock,
  ExternalLink,
  FileCheck2,
  HelpCircle,
  MessageSquareQuote,
  XCircle,
} from 'lucide-react';
import { cn, getSpanStyleMeta } from '@/lib/utils';
import type { ClaimSpan, EvidenceItem, MathCheck, SpanStatusType } from '@/types';

function SpanStatusIcon({ status }: { status: SpanStatusType }) {
  switch (status) {
    case 'verified':
      return <CheckCircle2 className="h-3.5 w-3.5 text-emerald-700 shrink-0" />;
    case 'inaccurate':
      return <XCircle className="h-3.5 w-3.5 text-rose-700 shrink-0" />;
    case 'misleading':
    case 'context_missing':
      return <AlertTriangle className="h-3.5 w-3.5 text-amber-700 shrink-0" />;
    case 'outdated':
      return <Clock className="h-3.5 w-3.5 text-orange-700 shrink-0" />;
    case 'opinion':
      return <MessageSquareQuote className="h-3.5 w-3.5 text-indigo-700 shrink-0" />;
    default:
      return <HelpCircle className="h-3.5 w-3.5 text-slate-600 shrink-0" />;
  }
}

interface ClaimAnnotatorProps {
  claimText: string;
  spans: ClaimSpan[];
  evidence: EvidenceItem[];
  mathChecks: MathCheck[];
  whatIsAccurate?: string | null;
  whatIsInaccurate?: string | null;
  missingContext?: string | null;
  onSelectEvidence?: (evidenceId: string) => void;
}

export function ClaimAnnotator({
  claimText,
  spans,
  evidence,
  mathChecks,
  whatIsAccurate,
  whatIsInaccurate,
  missingContext,
  onSelectEvidence,
}: ClaimAnnotatorProps) {
  const sortedSpans = useMemo(
    () => [...spans].sort((a, b) => a.start_char - b.start_char),
    [spans]
  );

  const [selectedSpanId, setSelectedSpanId] = useState<string>(sortedSpans[0]?.id ?? '');
  const [filterMode, setFilterMode] = useState<'all' | 'issues' | 'accurate'>('all');

  const activeSpan = sortedSpans.find((s) => s.id === selectedSpanId) ?? sortedSpans[0];

  const visibleSpans = useMemo(() => {
    if (filterMode === 'issues') {
      return sortedSpans.filter((s) => s.status !== 'verified');
    }
    if (filterMode === 'accurate') {
      return sortedSpans.filter((s) => s.status === 'verified');
    }
    return sortedSpans;
  }, [sortedSpans, filterMode]);

  // Build interleaved plain + highlighted text segments
  const segments = useMemo(() => {
    const parts: Array<{ type: 'text'; text: string } | { type: 'span'; span: ClaimSpan }> = [];
    let cursor = 0;
    for (const sp of sortedSpans) {
      const start = Math.max(cursor, Math.min(sp.start_char, claimText.length));
      const end = Math.max(start, Math.min(sp.end_char, claimText.length));
      if (start > cursor) {
        parts.push({ type: 'text', text: claimText.slice(cursor, start) });
      }
      if (end > start) {
        parts.push({ type: 'span', span: sp });
        cursor = end;
      }
    }
    if (cursor < claimText.length) {
      parts.push({ type: 'text', text: claimText.slice(cursor) });
    }
    return parts;
  }, [claimText, sortedSpans]);

  const linkedEvidence = useMemo(() => {
    if (!activeSpan) return [];
    const byId = evidence.filter((e) => activeSpan.linked_evidence_ids.includes(e.id));
    if (byId.length > 0) return byId;
    if (activeSpan.status === 'verified') {
      return evidence.filter((e) => e.evidence_type === 'supporting');
    }
    if (activeSpan.status === 'inaccurate' || activeSpan.status === 'misleading') {
      return evidence.filter((e) => e.evidence_type === 'contradicting');
    }
    return evidence.slice(0, 2);
  }, [activeSpan, evidence]);

  const linkedMath = useMemo(() => {
    if (!activeSpan) return [];
    return mathChecks.filter((m) => activeSpan.linked_math_ids.includes(m.id));
  }, [activeSpan, mathChecks]);

  return (
    <div className="space-y-4">
      {/* Header & Filter Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">
            Part-by-Part Claim Anatomy (Click any highlighted fragment)
          </h4>
          <p className="text-xs text-slate-500">
            Instead of a single binary pass/fail tag, each segment shows what is accurate vs. inaccurate and which proof backs it.
          </p>
        </div>
        <div className="flex items-center gap-1 rounded-lg border border-slate-200 bg-slate-100 p-0.5 text-xs">
          {[
            { id: 'all', label: `All (${sortedSpans.length})` },
            { id: 'issues', label: `Issues (${sortedSpans.filter((s) => s.status !== 'verified').length})` },
            { id: 'accurate', label: `Accurate (${sortedSpans.filter((s) => s.status === 'verified').length})` },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setFilterMode(tab.id as 'all' | 'issues' | 'accurate')}
              className={cn(
                'rounded-md px-2.5 py-1 font-medium transition-colors',
                filterMode === tab.id ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600 hover:text-slate-900'
              )}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Inline Annotated Claim Text */}
      <div className="rounded-xl border border-slate-200 bg-white p-4 sm:p-5 shadow-sm">
        <p className="text-base leading-8 text-slate-900">
          {segments.map((seg, idx) => {
            if (seg.type === 'text') {
              return <React.Fragment key={idx}>{seg.text}</React.Fragment>;
            }
            const sp = seg.span;
            const style = getSpanStyleMeta(sp.status);
            const isVisibleInFilter =
              filterMode === 'all' ||
              (filterMode === 'issues' && sp.status !== 'verified') ||
              (filterMode === 'accurate' && sp.status === 'verified');
            const isSelected = activeSpan?.id === sp.id;

            if (!isVisibleInFilter) {
              return (
                <span key={sp.id} className="text-slate-400">
                  {seg.span.span_text}
                </span>
              );
            }

            return (
              <button
                key={sp.id}
                type="button"
                onClick={() => setSelectedSpanId(sp.id)}
                className={cn(
                  'mx-0.5 inline rounded px-1.5 py-0.5 text-left transition-all cursor-pointer',
                  style.highlightClass,
                  isSelected && style.activeClass
                )}
              >
                <span className="inline-flex items-center gap-1 align-baseline">
                  <SpanStatusIcon status={sp.status} />
                  <span>{sp.span_text}</span>
                  <span
                    className={cn(
                      'ml-1 rounded px-1 py-0.2 text-[10px] font-semibold uppercase tracking-wide border',
                      style.pillClass
                    )}
                  >
                    {style.shortTag}
                  </span>
                </span>
              </button>
            );
          })}
        </p>

        {/* Legend */}
        <div className="mt-4 flex flex-wrap items-center gap-3 border-t border-slate-100 pt-3 text-xs text-slate-600">
          <span className="inline-flex items-center gap-1">
            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" /> Accurate
          </span>
          <span className="inline-flex items-center gap-1">
            <XCircle className="h-3.5 w-3.5 text-rose-600" /> Inaccurate
          </span>
          <span className="inline-flex items-center gap-1">
            <AlertTriangle className="h-3.5 w-3.5 text-amber-600" /> Misleading / Missing Context
          </span>
          <span className="inline-flex items-center gap-1">
            <Clock className="h-3.5 w-3.5 text-orange-600" /> Outdated
          </span>
          <span className="inline-flex items-center gap-1">
            <HelpCircle className="h-3.5 w-3.5 text-slate-500" /> Unverified / Insufficient
          </span>
        </div>
      </div>

      {/* Fragment Breakdown Pills + Connected Proof Inspector */}
      <div className="grid gap-4 lg:grid-cols-12">
        <div className="space-y-2 lg:col-span-5">
          <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Extracted Segments ({visibleSpans.length})
          </div>
          {visibleSpans.map((sp) => {
            const style = getSpanStyleMeta(sp.status);
            const active = activeSpan?.id === sp.id;
            return (
              <button
                key={sp.id}
                type="button"
                onClick={() => setSelectedSpanId(sp.id)}
                className={cn(
                  'w-full rounded-lg border p-3 text-left transition-all',
                  active
                    ? 'border-blue-600 bg-blue-50/40 ring-1 ring-blue-600'
                    : 'border-slate-200 bg-white hover:border-slate-300'
                )}
              >
                <div className="flex items-center justify-between gap-2">
                  <span
                    className={cn(
                      'inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-semibold',
                      style.pillClass
                    )}
                  >
                    <SpanStatusIcon status={sp.status} />
                    {style.label}
                  </span>
                  <span className="font-mono text-[10px] text-slate-400">
                    chars {sp.start_char}–{sp.end_char}
                  </span>
                </div>
                <p className="mt-1.5 line-clamp-2 text-xs font-medium text-slate-800">
                  “{sp.span_text}”
                </p>
              </button>
            );
          })}
        </div>

        <div className="lg:col-span-7">
          {activeSpan ? (
            <div className="rounded-xl border border-slate-200 bg-white p-4 sm:p-5 shadow-sm space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                <span
                  className={cn(
                    'inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold',
                    getSpanStyleMeta(activeSpan.status).pillClass
                  )}
                >
                  <SpanStatusIcon status={activeSpan.status} />
                  {getSpanStyleMeta(activeSpan.status).label}
                </span>
                <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-[11px] text-slate-600">
                  {activeSpan.issue_type}
                </span>
              </div>

              <div>
                <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Selected Fragment
                </div>
                <blockquote className="mt-1 rounded-lg bg-slate-50 px-3 py-2 text-sm font-medium text-slate-900 border-l-4 border-slate-400">
                  “{activeSpan.span_text}”
                </blockquote>
              </div>

              <div>
                <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Why This Part Is {getSpanStyleMeta(activeSpan.status).shortTag}
                </div>
                <p className="mt-1 text-sm leading-relaxed text-slate-700">{activeSpan.explanation}</p>
              </div>

              {/* Linked Deterministic Math Proof */}
              {linkedMath.length > 0 && (
                <div className="space-y-2">
                  <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-blue-700">
                    <Calculator className="h-3.5 w-3.5" /> Deterministic Python Proof
                  </div>
                  {linkedMath.map((mc) => (
                    <div key={mc.id} className="rounded-lg border border-blue-200 bg-blue-50/60 p-3 text-xs">
                      <div className="font-semibold text-slate-900">{mc.title}</div>
                      <div className="mt-1 font-mono text-blue-900">{mc.computed_summary}</div>
                      <div className="mt-1 text-slate-600">Formula: <code className="font-mono">{mc.formula}</code></div>
                    </div>
                  ))}
                </div>
              )}

              {/* Linked Supporting / Contradicting Evidence */}
              <div className="space-y-2">
                <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-slate-600">
                  <FileCheck2 className="h-3.5 w-3.5" /> Evidence Backing This Conclusion ({linkedEvidence.length})
                </div>
                {linkedEvidence.length > 0 ? (
                  linkedEvidence.map((ev) => (
                    <div
                      key={ev.id}
                      className="rounded-lg border border-slate-200 bg-slate-50/70 p-3 text-xs space-y-1.5"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="font-semibold text-slate-900">{ev.publisher}</span>
                        <span
                          className={cn(
                            'rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase',
                            ev.evidence_type === 'supporting' && 'bg-emerald-100 text-emerald-800',
                            ev.evidence_type === 'contradicting' && 'bg-rose-100 text-rose-800',
                            ev.evidence_type === 'contextual' && 'bg-blue-100 text-blue-800'
                          )}
                        >
                          {ev.evidence_type} • Score {ev.credibility_score.toFixed(0)}/100
                        </span>
                      </div>
                      <p className="text-slate-700 leading-relaxed">{ev.extracted_snippet}</p>
                      <div className="flex items-center justify-between pt-1">
                        <a
                          href={ev.source_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 font-medium text-blue-600 hover:underline"
                        >
                          {ev.source_title}
                          <ExternalLink className="h-3 w-3" />
                        </a>
                        {onSelectEvidence && (
                          <button
                            type="button"
                            onClick={() => onSelectEvidence(ev.id)}
                            className="text-slate-600 hover:text-slate-900 underline"
                          >
                            Full Credibility Card
                          </button>
                        )}
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="rounded-lg border border-dashed border-slate-300 p-3 text-xs text-slate-500">
                    No direct primary regulatory source matched this specific clause in the local corpus; deterministic calculation or missing-context disclosure applies.
                  </p>
                )}
              </div>
            </div>
          ) : null}
        </div>
      </div>

      {/* Explicit Accurate vs Inaccurate Summary Cards */}
      {(whatIsAccurate || whatIsInaccurate || missingContext) && (
        <div className="grid gap-3 md:grid-cols-3">
          <div className="rounded-xl border border-emerald-200 bg-emerald-50/50 p-4">
            <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-emerald-800">
              <CheckCircle2 className="h-4 w-4" /> What Is Accurate
            </div>
            <p className="mt-2 text-xs leading-relaxed text-slate-700">
              {whatIsAccurate || 'No independently corroborated factual segments were identified.'}
            </p>
          </div>
          <div className="rounded-xl border border-rose-200 bg-rose-50/50 p-4">
            <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-rose-800">
              <XCircle className="h-4 w-4" /> What Is Inaccurate / Misleading
            </div>
            <p className="mt-2 text-xs leading-relaxed text-slate-700">
              {whatIsInaccurate || 'No direct factual contradictions detected in this statement.'}
            </p>
          </div>
          <div className="rounded-xl border border-amber-200 bg-amber-50/50 p-4">
            <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-amber-800">
              <AlertTriangle className="h-4 w-4" /> Missing Context / Unverified
            </div>
            <p className="mt-2 text-xs leading-relaxed text-slate-700">
              {missingContext || 'No critical omissions flagged beyond standard market risk disclosures.'}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

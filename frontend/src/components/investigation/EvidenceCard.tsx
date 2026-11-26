import { useState } from 'react';
import { ChevronDown, ChevronUp, ExternalLink, ShieldCheck } from 'lucide-react';
import { cn } from '@/lib/utils';
import type { EvidenceItem } from '@/types';

export function EvidenceCard({ item, highlighted = false }: { item: EvidenceItem; highlighted?: boolean }) {
  const [expanded, setExpanded] = useState(false);

  const stanceBadge =
    item.evidence_type === 'supporting'
      ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
      : item.evidence_type === 'contradicting'
        ? 'bg-rose-50 text-rose-800 border-rose-200'
        : 'bg-blue-50 text-blue-800 border-blue-200';

  const breakdownEntries = [
    { label: 'Authority', val: item.credibility_breakdown.authority },
    { label: 'Transparency', val: item.credibility_breakdown.transparency },
    { label: 'Freshness', val: item.credibility_breakdown.freshness },
    { label: 'Primary Origin', val: item.credibility_breakdown.primary_vs_secondary },
    { label: 'Expertise', val: item.credibility_breakdown.domain_expertise },
    { label: 'Evidence Quality', val: item.credibility_breakdown.evidence_quality },
  ];

  return (
    <div
      id={`evidence-${item.id}`}
      className={cn(
        'rounded-xl border bg-white p-4 shadow-sm transition-all space-y-3',
        highlighted ? 'border-blue-600 ring-2 ring-blue-200' : 'border-slate-200'
      )}
    >
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className={cn('rounded-full border px-2.5 py-0.5 text-[11px] font-semibold uppercase', stanceBadge)}>
              {item.evidence_type}
            </span>
            <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-medium text-slate-700">
              <ShieldCheck className="h-3 w-3 text-blue-600" />
              {item.credibility_tier}
            </span>
            {item.is_primary_source && (
              <span className="rounded bg-blue-50 px-2 py-0.5 text-[10px] font-semibold text-blue-700">
                Primary Source
              </span>
            )}
            {item.is_outdated && (
              <span className="rounded bg-orange-50 px-2 py-0.5 text-[10px] font-semibold text-orange-800">
                Historical / Aged
              </span>
            )}
          </div>
          <h5 className="text-sm font-semibold text-slate-900">{item.source_title}</h5>
          <p className="text-xs text-slate-500">
            {item.publisher} • Published: <span className="font-mono">{item.publication_date}</span>
          </p>
        </div>

        <div className="text-right">
          <div className="text-[11px] uppercase tracking-wider text-slate-400">Credibility</div>
          <div className="font-mono text-lg font-bold text-slate-900">{item.credibility_score.toFixed(0)}/100</div>
          <div className="text-[11px] text-slate-500">Relevance {item.relevance.toFixed(0)}%</div>
        </div>
      </div>

      <p className="text-xs font-medium text-slate-700">{item.stance_summary}</p>
      <blockquote className="rounded-lg bg-slate-50 p-3 text-xs leading-relaxed text-slate-700 border-l-2 border-slate-300">
        {item.extracted_snippet}
      </blockquote>

      <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
        <a
          href={item.source_url}
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-blue-600 hover:underline"
        >
          Visit Official Source <ExternalLink className="h-3.5 w-3.5" />
        </a>
        <button
          type="button"
          onClick={() => setExpanded(!expanded)}
          className="inline-flex items-center gap-1 text-xs font-medium text-slate-600 hover:text-slate-900"
        >
          Credibility Rubric
          {expanded ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
        </button>
      </div>

      {expanded && (
        <div className="grid grid-cols-2 gap-2.5 border-t border-slate-100 pt-3 sm:grid-cols-3">
          {breakdownEntries.map((entry) => (
            <div key={entry.label} className="space-y-1">
              <div className="flex justify-between text-[11px] text-slate-600">
                <span>{entry.label}</span>
                <span className="font-mono font-semibold">{entry.val.toFixed(0)}</span>
              </div>
              <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
                <div className="h-full rounded-full bg-blue-600" style={{ width: `${Math.min(100, entry.val)}%` }} />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

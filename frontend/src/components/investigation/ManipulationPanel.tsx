import { AlertOctagon, ShieldAlert } from 'lucide-react';
import { cn } from '@/lib/utils';
import type { ManipulationFlag } from '@/types';

export function ManipulationPanel({ flags }: { flags: ManipulationFlag[] }) {
  if (!flags.length) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-4 text-xs text-slate-600">
        No explicit financial manipulation red flags detected by pattern rules. Always verify primary disclosures independently.
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {flags.map((flag, i) => (
        <div
          key={`${flag.pattern_id}-${i}`}
          className={cn(
            'rounded-xl border bg-white p-4 shadow-sm space-y-2.5',
            flag.severity === 'high' && 'border-l-4 border-l-rose-600 border-slate-200',
            flag.severity === 'medium' && 'border-l-4 border-l-amber-500 border-slate-200',
            flag.severity === 'low' && 'border-l-4 border-l-blue-500 border-slate-200'
          )}
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-semibold text-sm text-slate-900">
              {flag.severity === 'high' ? (
                <AlertOctagon className="h-4 w-4 text-rose-600" />
              ) : (
                <ShieldAlert className="h-4 w-4 text-amber-600" />
              )}
              {flag.title}
            </div>
            <span
              className={cn(
                'rounded-full px-2.5 py-0.5 text-[11px] font-semibold uppercase',
                flag.severity === 'high' && 'bg-rose-100 text-rose-800',
                flag.severity === 'medium' && 'bg-amber-100 text-amber-800',
                flag.severity === 'low' && 'bg-blue-100 text-blue-800'
              )}
            >
              {flag.severity} risk • {flag.category}
            </span>
          </div>

          <div className="grid gap-2 text-xs sm:grid-cols-2">
            <div>
              <span className="font-semibold text-slate-800">What is suspicious: </span>
              <span className="text-slate-600">{flag.what_is_suspicious}</span>
            </div>
            <div>
              <span className="font-semibold text-slate-800">Why it is suspicious: </span>
              <span className="text-slate-600">{flag.why_suspicious}</span>
            </div>
            <div>
              <span className="font-semibold text-slate-800">Supporting concern evidence: </span>
              <span className="text-slate-600">{flag.evidence_supporting_concern}</span>
            </div>
            <div>
              <span className="font-semibold text-slate-800">What is missing: </span>
              <span className="text-slate-600">{flag.missing_information}</span>
            </div>
          </div>

          <div className="rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-800 border border-slate-200">
            <strong>What to verify independently:</strong> {flag.what_to_verify}
          </div>
        </div>
      ))}
    </div>
  );
}

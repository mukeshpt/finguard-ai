import { Calculator, CheckCircle2, Info, XCircle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card';
import { cn } from '@/lib/utils';
import type { MathCheck } from '@/types';

export function MathProofCard({ check }: { check: MathCheck }) {
  const badge =
    check.is_accurate === false
      ? { text: 'Mathematically Incorrect', cls: 'bg-rose-50 text-rose-800 border-rose-200', icon: XCircle }
      : check.is_accurate === true
        ? { text: 'Mathematically Consistent', cls: 'bg-emerald-50 text-emerald-800 border-emerald-200', icon: CheckCircle2 }
        : { text: 'Computed Context Check', cls: 'bg-blue-50 text-blue-800 border-blue-200', icon: Info };

  const Icon = badge.icon;

  return (
    <Card className="border-slate-200">
      <CardHeader className="pb-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle className="flex items-center gap-2 text-sm">
            <Calculator className="h-4 w-4 text-blue-600" />
            {check.title}
          </CardTitle>
          <span className={cn('inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium', badge.cls)}>
            <Icon className="h-3.5 w-3.5" />
            {badge.text}
          </span>
        </div>
      </CardHeader>
      <CardContent className="space-y-3 text-xs">
        <div className="grid gap-2 sm:grid-cols-2">
          <div className="rounded-lg bg-slate-50 p-3 border border-slate-200">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">Claimed / Implied</div>
            <p className="mt-1 text-slate-800">{check.claimed_summary}</p>
          </div>
          <div className="rounded-lg bg-blue-50/70 p-3 border border-blue-200">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-blue-800">Python Deterministic Result</div>
            <p className="mt-1 font-mono font-medium text-blue-950">{check.computed_summary}</p>
          </div>
        </div>
        <div className="rounded-lg bg-slate-900 p-3 text-slate-100 font-mono text-[11px] space-y-1">
          <div className="text-blue-300">Formula: {check.formula}</div>
          {check.step_by_step.map((step, i) => (
            <div key={i} className="text-slate-300">
              {i + 1}. {step}
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}

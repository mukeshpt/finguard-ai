import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  HelpCircle,
  MessageSquareQuote,
  Scale,
  XCircle,
} from 'lucide-react';
import { cn, getVerdictMeta } from '@/lib/utils';
import type { VerdictType } from '@/types';

export function VerdictIcon({ verdict, className = 'h-4 w-4' }: { verdict: string; className?: string }) {
  switch (verdict) {
    case 'Verified':
      return <CheckCircle2 className={cn(className, 'text-emerald-600')} />;
    case 'Partially True':
      return <Scale className={cn(className, 'text-amber-600')} />;
    case 'Misleading':
      return <AlertTriangle className={cn(className, 'text-amber-600')} />;
    case 'Factually False':
      return <XCircle className={cn(className, 'text-rose-600')} />;
    case 'Outdated':
      return <Clock className={cn(className, 'text-orange-600')} />;
    case 'Satirical or Opinion-Based':
      return <MessageSquareQuote className={cn(className, 'text-indigo-600')} />;
    default:
      return <HelpCircle className={cn(className, 'text-blue-600')} />;
  }
}

export function VerdictBadge({
  verdict,
  confidence,
  size = 'md',
}: {
  verdict: VerdictType | string;
  confidence?: number;
  size?: 'sm' | 'md' | 'lg';
}) {
  const meta = getVerdictMeta(verdict);
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 rounded-full border font-semibold',
        meta.badgeClass,
        size === 'sm' && 'px-2.5 py-0.5 text-xs',
        size === 'md' && 'px-3 py-1 text-xs',
        size === 'lg' && 'px-3.5 py-1.5 text-sm'
      )}
    >
      <VerdictIcon verdict={verdict} className={size === 'lg' ? 'h-4 w-4' : 'h-3.5 w-3.5'} />
      <span>{meta.label}</span>
      {typeof confidence === 'number' && (
        <span className="ml-0.5 font-mono text-[11px] opacity-80">({confidence.toFixed(0)}%)</span>
      )}
    </span>
  );
}

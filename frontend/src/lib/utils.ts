import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';
import type { SpanStatusType, VerdictType } from '@/types';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(iso: string): string {
  try {
    return new Intl.DateTimeFormat('en-IN', {
      dateStyle: 'medium',
      timeStyle: 'short',
    }).format(new Date(iso));
  } catch {
    return iso;
  }
}

export interface VerdictMeta {
  label: string;
  badgeClass: string;
  borderClass: string;
  dotClass: string;
  description: string;
}

export function getVerdictMeta(verdict: VerdictType | string): VerdictMeta {
  switch (verdict) {
    case 'Verified':
      return {
        label: 'Verified',
        badgeClass: 'bg-emerald-50 text-emerald-800 border-emerald-200',
        borderClass: 'border-l-emerald-500',
        dotClass: 'bg-emerald-500',
        description: 'Corroborated by authoritative sources and consistent with mathematical checks.',
      };
    case 'Partially True':
      return {
        label: 'Partially True',
        badgeClass: 'bg-amber-50 text-amber-800 border-amber-200',
        borderClass: 'border-l-amber-500',
        dotClass: 'bg-amber-500',
        description: 'Contains verified factual elements alongside inaccurate, exaggerated, or omitted context.',
      };
    case 'Misleading':
      return {
        label: 'Misleading',
        badgeClass: 'bg-amber-50 text-amber-900 border-amber-300',
        borderClass: 'border-l-amber-600',
        dotClass: 'bg-amber-600',
        description: 'Uses manipulative framing, selective data, or prohibited financial promises.',
      };
    case 'Factually False':
      return {
        label: 'Factually False',
        badgeClass: 'bg-rose-50 text-rose-800 border-rose-200',
        borderClass: 'border-l-rose-600',
        dotClass: 'bg-rose-600',
        description: 'Directly contradicted by official regulatory sources or deterministic arithmetic.',
      };
    case 'Outdated':
      return {
        label: 'Outdated',
        badgeClass: 'bg-orange-50 text-orange-800 border-orange-200',
        borderClass: 'border-l-orange-500',
        dotClass: 'bg-orange-500',
        description: 'Historical policy or older circular presented with misleading current urgency.',
      };
    case 'Unsupported':
      return {
        label: 'Unsupported',
        badgeClass: 'bg-slate-100 text-slate-800 border-slate-300',
        borderClass: 'border-l-slate-500',
        dotClass: 'bg-slate-500',
        description: 'Lacks verifiable regulatory evidence or primary factual substantiation.',
      };
    case 'Satirical or Opinion-Based':
      return {
        label: 'Opinion / Satire',
        badgeClass: 'bg-indigo-50 text-indigo-800 border-indigo-200',
        borderClass: 'border-l-indigo-500',
        dotClass: 'bg-indigo-500',
        description: 'Expresses subjective personal commentary or satire rather than a verifiable factual claim.',
      };
    default:
      return {
        label: 'Insufficient Evidence',
        badgeClass: 'bg-blue-50 text-blue-800 border-blue-200',
        borderClass: 'border-l-blue-500',
        dotClass: 'bg-blue-500',
        description: 'Neither proven nor refuted by available evidence; requires independent primary verification.',
      };
  }
}

export interface SpanStyleMeta {
  label: string;
  shortTag: string;
  highlightClass: string;
  activeClass: string;
  pillClass: string;
}

export function getSpanStyleMeta(status: SpanStatusType): SpanStyleMeta {
  switch (status) {
    case 'verified':
      return {
        label: 'Accurate / Supported',
        shortTag: 'Accurate',
        highlightClass: 'bg-emerald-50/90 text-emerald-950 border-b-2 border-emerald-500 hover:bg-emerald-100',
        activeClass: 'ring-2 ring-emerald-500 bg-emerald-100',
        pillClass: 'bg-emerald-100 text-emerald-800 border-emerald-300',
      };
    case 'inaccurate':
      return {
        label: 'Inaccurate / Contradicted',
        shortTag: 'Inaccurate',
        highlightClass: 'bg-rose-50/90 text-rose-950 border-b-2 border-rose-500 hover:bg-rose-100',
        activeClass: 'ring-2 ring-rose-500 bg-rose-100',
        pillClass: 'bg-rose-100 text-rose-800 border-rose-300',
      };
    case 'misleading':
      return {
        label: 'Misleading Framing',
        shortTag: 'Misleading',
        highlightClass: 'bg-amber-50/90 text-amber-950 border-b-2 border-amber-500 hover:bg-amber-100',
        activeClass: 'ring-2 ring-amber-500 bg-amber-100',
        pillClass: 'bg-amber-100 text-amber-900 border-amber-300',
      };
    case 'outdated':
      return {
        label: 'Outdated Context',
        shortTag: 'Outdated',
        highlightClass: 'bg-orange-50/90 text-orange-950 border-b-2 border-orange-500 hover:bg-orange-100',
        activeClass: 'ring-2 ring-orange-500 bg-orange-100',
        pillClass: 'bg-orange-100 text-orange-800 border-orange-300',
      };
    case 'context_missing':
      return {
        label: 'Missing Context',
        shortTag: 'Context Gap',
        highlightClass: 'bg-amber-50/70 text-slate-900 border-b-2 border-dashed border-amber-500 hover:bg-amber-100',
        activeClass: 'ring-2 ring-amber-500 bg-amber-100',
        pillClass: 'bg-amber-50 text-amber-800 border-amber-300',
      };
    case 'opinion':
      return {
        label: 'Opinion / Subjective',
        shortTag: 'Opinion',
        highlightClass: 'bg-indigo-50 text-indigo-950 border-b-2 border-indigo-400 hover:bg-indigo-100',
        activeClass: 'ring-2 ring-indigo-500 bg-indigo-100',
        pillClass: 'bg-indigo-100 text-indigo-800 border-indigo-300',
      };
    default:
      return {
        label: 'Unsupported / Unverified',
        shortTag: 'Unverified',
        highlightClass: 'bg-slate-100 text-slate-900 border-b-2 border-dashed border-slate-500 hover:bg-slate-200',
        activeClass: 'ring-2 ring-blue-500 bg-slate-200',
        pillClass: 'bg-slate-100 text-slate-800 border-slate-300',
      };
  }
}

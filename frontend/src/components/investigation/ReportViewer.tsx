import { useState } from 'react';
import {
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Copy,
  Download,
  ExternalLink,
  Share2,
} from 'lucide-react';
import { api } from '@/lib/api';
import { cn, getSpanStyleMeta } from '@/lib/utils';
import { Button } from '@/components/ui/Button';
import type { ClaimSpan, InvestigationReport } from '@/types';

function formatKeyLabel(key: string): string {
  return key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

function ReportDetailsView({ details }: { details: unknown }) {
  if (details === null || details === undefined) {
    return <p className="text-xs text-slate-500">No entries recorded for this section.</p>;
  }
  if (typeof details === 'string' || typeof details === 'number' || typeof details === 'boolean') {
    return <p className="text-xs leading-relaxed text-slate-700 whitespace-pre-wrap">{String(details)}</p>;
  }
  if (Array.isArray(details)) {
    if (details.length === 0) {
      return <p className="text-xs text-slate-500">None detected for this investigation.</p>;
    }
    return (
      <div className="space-y-2.5">
        {details.map((item, idx) => {
          if (typeof item !== 'object' || item === null) {
            return (
              <div key={idx} className="flex items-start gap-2 text-xs text-slate-700">
                <CheckCircle2 className="h-3.5 w-3.5 text-blue-600 shrink-0 mt-0.5" />
                <span>{String(item)}</span>
              </div>
            );
          }
          const rec = item as Record<string, unknown>;
          const url = typeof rec.source_url === 'string' ? rec.source_url : typeof rec.url === 'string' ? rec.url : null;
          const spans = Array.isArray(rec.spans) ? (rec.spans as ClaimSpan[]) : null;
          return (
            <div key={idx} className="rounded-lg border border-slate-200 bg-white p-3 space-y-2">
              <div className="grid gap-1.5 sm:grid-cols-2">
                {Object.entries(rec).map(([k, v]) => {
                  if (v === null || v === undefined || k === 'spans' || k === 'credibility_breakdown' || k === 'id') {
                    return null;
                  }
                  if (Array.isArray(v)) {
                    return (
                      <div key={k} className="sm:col-span-2 text-xs">
                        <span className="font-semibold text-slate-700">{formatKeyLabel(k)}: </span>
                        <span className="text-slate-600">{v.map((x) => String(x)).join(' • ')}</span>
                      </div>
                    );
                  }
                  return (
                    <div key={k} className="text-xs">
                      <span className="font-semibold text-slate-700">{formatKeyLabel(k)}: </span>
                      <span className="text-slate-600">{String(v)}</span>
                    </div>
                  );
                })}
              </div>
              {spans && spans.length > 0 && (
                <div className="flex flex-wrap gap-1.5 border-t border-slate-100 pt-2">
                  {spans.map((sp) => {
                    const style = getSpanStyleMeta(sp.status);
                    return (
                      <span
                        key={sp.id}
                        className={cn('rounded border px-2 py-0.5 text-[11px] font-medium', style.pillClass)}
                      >
                        [{style.shortTag}] “{sp.span_text}”
                      </span>
                    );
                  })}
                </div>
              )}
              {url && (
                <a
                  href={url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:underline"
                >
                  Open Source ({url}) <ExternalLink className="h-3 w-3" />
                </a>
              )}
            </div>
          );
        })}
      </div>
    );
  }

  const obj = details as Record<string, unknown>;
  return (
    <div className="grid gap-2.5 sm:grid-cols-2">
      {Object.entries(obj).map(([k, v]) => {
        if (v === null || v === undefined || (Array.isArray(v) && v.length === 0)) {
          return null;
        }
        return (
          <div
            key={k}
            className={cn(
              'rounded-lg border border-slate-200 bg-white p-3 text-xs',
              (Array.isArray(v) || String(v).length > 90) && 'sm:col-span-2'
            )}
          >
            <div className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              {formatKeyLabel(k)}
            </div>
            {Array.isArray(v) ? (
              <ul className="mt-1.5 list-disc pl-4 space-y-1 text-slate-700">
                {v.map((entry, idx) => (
                  <li key={idx}>{String(entry)}</li>
                ))}
              </ul>
            ) : (
              <p className="mt-1 text-slate-800 whitespace-pre-wrap leading-relaxed">{String(v)}</p>
            )}
          </div>
        );
      })}
    </div>
  );
}

export function ReportViewer({ report }: { report: InvestigationReport }) {
  const [openSections, setOpenSections] = useState<Record<number, boolean>>({
    1: true,
    3: true,
    4: true,
    6: true,
    10: true,
    12: true,
  });
  const [copied, setCopied] = useState(false);
  const [shareState, setShareState] = useState<{ is_shared: boolean; share_token?: string | null }>({
    is_shared: report.is_shared,
    share_token: report.share_token,
  });
  const [exporting, setExporting] = useState(false);

  const toggleSection = (num: number) =>
    setOpenSections((prev) => ({ ...prev, [num]: !prev[num] }));

  const handleCopy = async () => {
    await navigator.clipboard.writeText(report.markdown_content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleExport = async (format: 'pdf' | 'markdown' | 'json') => {
    setExporting(true);
    try {
      const blob = await api.exportReportBlob(report.id, format);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `finguard-report-${report.investigation_id.slice(0, 8)}.${format === 'markdown' ? 'md' : format}`;
      a.click();
      URL.revokeObjectURL(url);
    } finally {
      setExporting(false);
    }
  };

  const handleToggleShare = async () => {
    const res = await api.toggleShareReport(report.id, !shareState.is_shared);
    setShareState(res);
  };

  const shareUrl = shareState.share_token
    ? `${window.location.origin}/shared/${shareState.share_token}`
    : null;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <div>
          <h3 className="text-sm font-semibold text-slate-900">13-Section Structured Investigation Report</h3>
          <p className="text-xs text-slate-500">
            Factual records, deterministic calculations, retrieved evidence, and analytical reasoning are explicitly separated.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Button variant="outline" size="sm" onClick={handleCopy}>
            {copied ? <Check className="h-3.5 w-3.5 text-emerald-600" /> : <Copy className="h-3.5 w-3.5" />}
            {copied ? 'Copied' : 'Copy Markdown'}
          </Button>
          <Button variant="outline" size="sm" onClick={() => handleExport('pdf')} disabled={exporting}>
            <Download className="h-3.5 w-3.5" />
            Export PDF
          </Button>
          <Button variant="outline" size="sm" onClick={() => handleExport('json')} disabled={exporting}>
            JSON
          </Button>
          {!report.is_demo && (
            <Button
              variant={shareState.is_shared ? 'primary' : 'outline'}
              size="sm"
              onClick={handleToggleShare}
            >
              <Share2 className="h-3.5 w-3.5" />
              {shareState.is_shared ? 'Sharing On' : 'Share Report'}
            </Button>
          )}
        </div>
      </div>

      {shareState.is_shared && shareUrl && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-blue-200 bg-blue-50 px-4 py-2.5 text-xs text-blue-900">
          <span>
            <strong>Shareable Read-Only Link:</strong>{' '}
            <code className="font-mono underline">{shareUrl}</code>
          </span>
          <Button
            variant="outline"
            size="sm"
            onClick={() => navigator.clipboard.writeText(shareUrl)}
          >
            Copy Link
          </Button>
        </div>
      )}

      <div className="space-y-2.5">
        {report.sections.map((sec) => {
          const isOpen = !!openSections[sec.section_number];
          return (
            <div key={sec.section_number} className="rounded-xl border border-slate-200 bg-white overflow-hidden">
              <button
                type="button"
                onClick={() => toggleSection(sec.section_number)}
                className="flex w-full items-center justify-between gap-3 px-4 py-3.5 text-left hover:bg-slate-50"
              >
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs font-semibold text-blue-700">
                      #{sec.section_number.toString().padStart(2, '0')}
                    </span>
                    <span className="text-sm font-semibold text-slate-900">{sec.title}</span>
                    <span
                      className={cn(
                        'rounded px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide',
                        sec.fact_vs_ai_label.includes('Deterministic') && 'bg-blue-100 text-blue-800',
                        sec.fact_vs_ai_label.includes('Evidence') && 'bg-emerald-100 text-emerald-800',
                        sec.fact_vs_ai_label.includes('Factual') && 'bg-slate-100 text-slate-800',
                        sec.fact_vs_ai_label.includes('AI') && 'bg-amber-100 text-amber-800',
                        sec.fact_vs_ai_label.includes('Advisory') && 'bg-indigo-100 text-indigo-800'
                      )}
                    >
                      {sec.fact_vs_ai_label}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-600">{sec.summary}</p>
                </div>
                {isOpen ? (
                  <ChevronUp className="h-4 w-4 shrink-0 text-slate-500" />
                ) : (
                  <ChevronDown className="h-4 w-4 shrink-0 text-slate-500" />
                )}
              </button>
              {isOpen && (
                <div className="border-t border-slate-100 bg-slate-50/70 px-4 py-3.5">
                  <ReportDetailsView details={sec.details} />
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';
import { api } from '@/lib/api';
import { ReportViewer } from '@/components/investigation/ReportViewer';
import { VerdictBadge } from '@/components/investigation/VerdictBadge';
import type { InvestigationReport } from '@/types';

export function SharedReportPage() {
  const { shareToken } = useParams<{ shareToken: string }>();
  const [report, setReport] = useState<InvestigationReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!shareToken) return;
    api
      .getSharedReport(shareToken)
      .then(setReport)
      .catch((err) => setError(err instanceof Error ? err.message : 'Shared report unavailable'));
  }, [shareToken]);

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-navy-950 text-white">
        <div className="mx-auto flex h-14 max-w-5xl items-center justify-between px-4">
          <Link to="/" className="flex items-center gap-2 font-semibold">
            <ShieldCheck className="h-5 w-5 text-blue-400" />
            FinGuard AI • Shared Report
          </Link>
          <Link to="/analyzer" className="text-xs text-blue-300 hover:underline">
            Verify Your Own Claim →
          </Link>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-4 py-8 space-y-6">
        {error && (
          <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">{error}</div>
        )}
        {report && (
          <>
            <div className="rounded-xl border border-slate-200 bg-white p-5 flex flex-wrap items-center justify-between gap-3">
              <div>
                <h1 className="text-xl font-bold text-slate-900">{report.title}</h1>
                <p className="text-xs text-slate-500">Shared read-only investigation dossier</p>
              </div>
              <VerdictBadge verdict={report.overall_verdict} confidence={report.confidence_score} size="lg" />
            </div>
            <ReportViewer report={report} />
          </>
        )}
      </main>
    </div>
  );
}

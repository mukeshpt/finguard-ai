import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Download, ExternalLink } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { api } from '@/lib/api';
import { formatDate } from '@/lib/utils';
import { AppShell } from '@/components/layout/AppShell';
import { Button } from '@/components/ui/Button';
import { VerdictBadge } from '@/components/investigation/VerdictBadge';
import type { InvestigationReport } from '@/types';

export function SavedReportsPage() {
  const { user } = useAuth();
  const [reports, setReports] = useState<InvestigationReport[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) {
      setLoading(false);
      return;
    }
    api
      .listReports(true)
      .then(setReports)
      .finally(() => setLoading(false));
  }, [user]);

  const downloadPdf = async (rep: InvestigationReport) => {
    const blob = await api.exportReportBlob(rep.id, 'pdf');
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `finguard-report-${rep.investigation_id.slice(0, 8)}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Saved Reports</h1>
          <p className="text-sm text-slate-500">
            Bookmarked investigation dossiers ready for PDF export and sharing.
          </p>
        </div>

        {!user ? (
          <div className="rounded-xl border border-amber-200 bg-amber-50 p-5 text-sm text-amber-900">
            Please <Link to="/auth" className="font-semibold underline">sign in</Link> to access your saved reports.
          </div>
        ) : loading ? (
          <div className="text-sm text-slate-500">Loading saved reports...</div>
        ) : reports.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-600">
            No saved reports yet. Open any investigation in your history and click <strong>Save Report</strong>.
          </div>
        ) : (
          <div className="space-y-3">
            {reports.map((rep) => (
              <div
                key={rep.id}
                className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm"
              >
                <div className="space-y-1">
                  <div className="text-sm font-semibold text-slate-900">{rep.title}</div>
                  <div className="text-xs text-slate-500">
                    {rep.sections.length} sections • {formatDate(rep.created_at)}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <VerdictBadge verdict={rep.overall_verdict} confidence={rep.confidence_score} size="sm" />
                  <Button variant="outline" size="sm" onClick={() => downloadPdf(rep)}>
                    <Download className="h-3.5 w-3.5" /> PDF
                  </Button>
                  <Link to={`/investigations/${rep.investigation_id}`}>
                    <Button variant="primary" size="sm">
                      Open <ExternalLink className="h-3.5 w-3.5" />
                    </Button>
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}

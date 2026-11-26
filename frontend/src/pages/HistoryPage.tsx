import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Bookmark, BookmarkCheck, Search, Trash2 } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { api } from '@/lib/api';
import { formatDate } from '@/lib/utils';
import { AppShell } from '@/components/layout/AppShell';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { VerdictBadge } from '@/components/investigation/VerdictBadge';
import type { InvestigationSummary } from '@/types';

export function HistoryPage() {
  const { user } = useAuth();
  const [items, setItems] = useState<InvestigationSummary[]>([]);
  const [demos, setDemos] = useState<InvestigationSummary[]>([]);
  const [search, setSearch] = useState('');
  const [verdictFilter, setVerdictFilter] = useState('All');
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    setLoading(true);
    try {
      if (user) {
        const list = await api.listInvestigations({
          search: search || undefined,
          verdict: verdictFilter,
        });
        setItems(list);
      } else {
        setItems([]);
      }
      const demoList = await api.listDemos();
      setDemos(demoList);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [user, verdictFilter]);

  const handleDelete = async (id: string) => {
    if (!window.confirm('Delete this private investigation?')) return;
    await api.deleteInvestigation(id);
    setItems((prev) => prev.filter((x) => x.id !== id));
  };

  const handleToggleSave = async (id: string) => {
    const res = await api.toggleSaveInvestigation(id);
    setItems((prev) => prev.map((x) => (x.id === id ? { ...x, is_saved: res.is_saved } : x)));
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900">Investigation History</h1>
            <p className="text-sm text-slate-500">
              Your private claims, verdicts, and verification records isolated to your account.
            </p>
          </div>
          <Link to="/analyzer">
            <Button variant="primary">New Investigation</Button>
          </Link>
        </div>

        {user ? (
          <>
            <div className="flex flex-wrap items-center gap-3">
              <div className="relative flex-1 min-w-[220px]">
                <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
                <Input
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && loadData()}
                  placeholder="Search your investigations..."
                  className="pl-9"
                />
              </div>
              <select
                value={verdictFilter}
                onChange={(e) => setVerdictFilter(e.target.value)}
                className="h-10 rounded-lg border border-slate-300 bg-white px-3 text-sm text-slate-700"
              >
                <option value="All">All Verdicts</option>
                <option value="Verified">Verified</option>
                <option value="Partially True">Partially True</option>
                <option value="Misleading">Misleading</option>
                <option value="Factually False">Factually False</option>
                <option value="Outdated">Outdated</option>
                <option value="Unsupported">Unsupported</option>
                <option value="Insufficient Evidence">Insufficient Evidence</option>
              </select>
              <Button variant="outline" onClick={loadData}>Filter</Button>
            </div>

            {loading ? (
              <div className="text-sm text-slate-500">Loading your history...</div>
            ) : items.length === 0 ? (
              <div className="rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center space-y-3">
                <p className="text-sm text-slate-600">No private investigations found matching your filter.</p>
                <Link to="/analyzer">
                  <Button variant="primary" size="sm">Analyze Your First Claim</Button>
                </Link>
              </div>
            ) : (
              <div className="space-y-3">
                {items.map((item) => (
                  <div
                    key={item.id}
                    className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm"
                  >
                    <div className="min-w-0 flex-1 space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <Link
                          to={`/investigations/${item.id}`}
                          className="text-sm font-semibold text-slate-900 hover:text-blue-600"
                        >
                          {item.title}
                        </Link>
                        {item.is_demo && (
                          <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-semibold text-amber-800">
                            DEMO
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-500">
                        {item.primary_category} • {item.input_type.toUpperCase()} • {item.claim_count} claim(s) •{' '}
                        {formatDate(item.created_at)}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <VerdictBadge verdict={item.overall_verdict} confidence={item.confidence_score} size="sm" />
                      {!item.is_demo && (
                        <>
                          <button
                            type="button"
                            onClick={() => handleToggleSave(item.id)}
                            className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
                            title="Save report"
                          >
                            {item.is_saved ? (
                              <BookmarkCheck className="h-4 w-4 text-blue-600" />
                            ) : (
                              <Bookmark className="h-4 w-4" />
                            )}
                          </button>
                          <button
                            type="button"
                            onClick={() => handleDelete(item.id)}
                            className="rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                            title="Delete investigation"
                          >
                            <Trash2 className="h-4 w-4" />
                          </button>
                        </>
                      )}
                      <Link to={`/investigations/${item.id}`}>
                        <Button variant="ghost" size="sm">
                          Inspect <ArrowRight className="h-3.5 w-3.5" />
                        </Button>
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </>
        ) : (
          <div className="rounded-xl border border-amber-200 bg-amber-50 p-5 text-sm text-amber-900 space-y-2">
            <p>Sign in to view and manage your private investigation history.</p>
            <Link to="/auth">
              <Button variant="primary" size="sm">Sign In / Demo Access</Button>
            </Link>
          </div>
        )}

        {/* Clearly Labeled Demo Case Studies */}
        {demos.length > 0 && (
          <div className="space-y-3 pt-4 border-t border-slate-200">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-500">
              Demonstration Benchmark Cases (Read-Only Reference)
            </h2>
            <div className="grid gap-3 md:grid-cols-2">
              {demos.map((d) => (
                <Link
                  key={d.id}
                  to={`/investigations/${d.id}`}
                  className="rounded-xl border border-slate-200 bg-white p-4 hover:border-blue-400 transition-colors space-y-2"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="rounded bg-amber-100 px-2 py-0.5 text-[10px] font-semibold text-amber-800">
                      DEMO CASE
                    </span>
                    <VerdictBadge verdict={d.overall_verdict} confidence={d.confidence_score} size="sm" />
                  </div>
                  <div className="text-sm font-semibold text-slate-900">{d.title}</div>
                  <div className="text-xs text-slate-500">{d.primary_category}</div>
                </Link>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}

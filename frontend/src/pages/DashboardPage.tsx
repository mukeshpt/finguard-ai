import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  FileSearch,
  HelpCircle,
  XCircle,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '@/lib/api';
import { formatDate } from '@/lib/utils';
import { AppShell } from '@/components/layout/AppShell';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { VerdictBadge } from '@/components/investigation/VerdictBadge';
import type { DashboardStats } from '@/types';

const VERDICT_COLORS: Record<string, string> = {
  Verified: '#059669',
  'Partially True': '#d97706',
  Misleading: '#ea580c',
  'Factually False': '#e11d48',
  Outdated: '#f97316',
  Unsupported: '#64748b',
  'Insufficient Evidence': '#2563eb',
  'Satirical or Opinion-Based': '#6366f1',
};

export function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getDashboardStats()
      .then(setStats)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load dashboard'))
      .finally(() => setLoading(false));
  }, []);

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900">Investigation Dashboard</h1>
            <p className="text-sm text-slate-500">
              Claims analyzed, verdict breakdowns, manipulation categories, and source reliability distributions.
            </p>
          </div>
          <Link to="/analyzer">
            <Button variant="primary">
              <FileSearch className="h-4 w-4" />
              Analyze New Claim
            </Button>
          </Link>
        </div>

        {loading && <div className="text-sm text-slate-500">Loading investigation telemetry...</div>}
        {error && (
          <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">{error}</div>
        )}

        {stats && (
          <>
            {/* Explicit Demo vs Live Banner */}
            <div
              className={`rounded-xl border px-4 py-3 text-xs flex flex-wrap items-center justify-between gap-2 ${
                stats.is_demo_fallback
                  ? 'border-amber-200 bg-amber-50 text-amber-900'
                  : 'border-emerald-200 bg-emerald-50 text-emerald-900'
              }`}
            >
              <span>
                <strong>{stats.is_demo_fallback ? 'DEMONSTRATION DATA:' : 'LIVE ACCOUNT DATA:'}</strong>{' '}
                {stats.demo_notice}
              </span>
              <Link to="/analyzer" className="font-semibold underline">
                Submit a Claim →
              </Link>
            </div>

            {/* KPI Summary Cards */}
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
              <Card>
                <CardContent className="pt-5">
                  <div className="flex items-center justify-between text-xs font-medium text-slate-500">
                    Total Claims Analyzed
                    <Activity className="h-4 w-4 text-blue-600" />
                  </div>
                  <div className="mt-2 font-mono text-2xl font-bold text-slate-900">
                    {stats.total_claims_analyzed}
                  </div>
                  <div className="mt-1 text-[11px] text-slate-500">
                    Across {stats.total_investigations} investigations
                  </div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="pt-5">
                  <div className="flex items-center justify-between text-xs font-medium text-slate-500">
                    Verified Claims
                    <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  </div>
                  <div className="mt-2 font-mono text-2xl font-bold text-emerald-700">
                    {stats.verified_claims}
                  </div>
                  <div className="mt-1 text-[11px] text-slate-500">Supported by primary sources</div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="pt-5">
                  <div className="flex items-center justify-between text-xs font-medium text-slate-500">
                    Misleading / Partial
                    <AlertTriangle className="h-4 w-4 text-amber-600" />
                  </div>
                  <div className="mt-2 font-mono text-2xl font-bold text-amber-700">
                    {stats.misleading_claims + stats.outdated_or_partial_claims}
                  </div>
                  <div className="mt-1 text-[11px] text-slate-500">Framing or context gaps</div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="pt-5">
                  <div className="flex items-center justify-between text-xs font-medium text-slate-500">
                    Factually False
                    <XCircle className="h-4 w-4 text-rose-600" />
                  </div>
                  <div className="mt-2 font-mono text-2xl font-bold text-rose-700">
                    {stats.false_claims}
                  </div>
                  <div className="mt-1 text-[11px] text-slate-500">Contradicted by math/docs</div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="pt-5">
                  <div className="flex items-center justify-between text-xs font-medium text-slate-500">
                    Unsupported / Uncertain
                    <HelpCircle className="h-4 w-4 text-blue-600" />
                  </div>
                  <div className="mt-2 font-mono text-2xl font-bold text-slate-800">
                    {stats.unsupported_or_insufficient_claims}
                  </div>
                  <div className="mt-1 text-[11px] text-slate-500">
                    Avg confidence {stats.average_confidence.toFixed(1)}%
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Interactive Charts */}
            <div className="grid gap-6 lg:grid-cols-2">
              <Card>
                <CardHeader>
                  <CardTitle>Claim Classifications Breakdown</CardTitle>
                  <CardDescription>Distribution of investigation outcomes across verified, misleading, and false claims.</CardDescription>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={stats.verdict_distribution}
                        dataKey="count"
                        nameKey="verdict"
                        cx="50%"
                        cy="50%"
                        innerRadius={55}
                        outerRadius={90}
                        paddingAngle={3}
                      >
                        {stats.verdict_distribution.map((entry) => (
                          <Cell
                            key={entry.verdict}
                            fill={VERDICT_COLORS[entry.verdict] || '#64748b'}
                          />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend wrapperStyle={{ fontSize: '12px' }} />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Financial Misinformation Categories</CardTitle>
                  <CardDescription>Volume of investigated claims by financial domain.</CardDescription>
                </CardHeader>
                <CardContent className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.category_distribution} layout="vertical" margin={{ left: 20, right: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                      <YAxis type="category" dataKey="category" width={145} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#2563eb" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Source Reliability Distribution</CardTitle>
                  <CardDescription>Evidence citations grouped by regulatory authority tier.</CardDescription>
                </CardHeader>
                <CardContent className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.source_reliability_distribution}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="tier" tick={{ fontSize: 10 }} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#059669" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Investigation Activity History</CardTitle>
                  <CardDescription>Daily investigation counts split by verified vs. misleading/false outcomes.</CardDescription>
                </CardHeader>
                <CardContent className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.activity_timeline}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Legend wrapperStyle={{ fontSize: '12px' }} />
                      <Bar dataKey="verified" name="Verified" fill="#059669" stackId="a" />
                      <Bar dataKey="misleading_or_false" name="Misleading / False" fill="#e11d48" stackId="a" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>

            {/* Recent Investigations */}
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Recent Investigations</CardTitle>
                    <CardDescription>Click any record to inspect span-level claim annotations and sources.</CardDescription>
                  </div>
                  <Link to="/history" className="text-xs font-medium text-blue-600 hover:underline">
                    View Full History →
                  </Link>
                </div>
              </CardHeader>
              <CardContent>
                <div className="divide-y divide-slate-100">
                  {stats.recent_investigations.map((item) => (
                    <Link
                      key={item.id}
                      to={`/investigations/${item.id}`}
                      className="flex flex-wrap items-center justify-between gap-3 py-3 hover:bg-slate-50 px-2 rounded-lg transition-colors"
                    >
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="truncate text-sm font-medium text-slate-900">{item.title}</span>
                          {item.is_demo && (
                            <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-semibold text-amber-800">
                              DEMO
                            </span>
                          )}
                        </div>
                        <div className="mt-0.5 text-xs text-slate-500">
                          {item.primary_category} • Input: {item.input_type.toUpperCase()} • {formatDate(item.created_at)}
                        </div>
                      </div>
                      <div className="flex items-center gap-3">
                        <VerdictBadge verdict={item.overall_verdict} confidence={item.confidence_score} size="sm" />
                        <ArrowRight className="h-4 w-4 text-slate-400" />
                      </div>
                    </Link>
                  ))}
                </div>
              </CardContent>
            </Card>
          </>
        )}
      </div>
    </AppShell>
  );
}

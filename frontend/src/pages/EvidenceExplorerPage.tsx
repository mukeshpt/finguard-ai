import { useEffect, useState } from 'react';
import { ExternalLink, Search, ShieldCheck } from 'lucide-react';
import { api } from '@/lib/api';
import { AppShell } from '@/components/layout/AppShell';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import type { KnowledgeSource } from '@/types';

export function EvidenceExplorerPage() {
  const [query, setQuery] = useState('');
  const [jurisdiction, setJurisdiction] = useState('All');
  const [sources, setSources] = useState<KnowledgeSource[]>([]);
  const [liveEnabled, setLiveEnabled] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .listEvidenceSources({ q: query || undefined, jurisdiction })
      .then((res) => {
        setSources(res.sources);
        setLiveEnabled(res.live_search_enabled);
      })
      .finally(() => setLoading(false));
  }, [query, jurisdiction]);

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Evidence Explorer</h1>
          <p className="text-sm text-slate-500">
            Browse FinGuard AI’s indexed Tier-1 &amp; Tier-2 regulatory knowledge corpus (RBI, SEBI, MoF, PIB, IRDAI, NSE, IMF, World Bank, OECD, SEC).
          </p>
        </div>

        <div className="rounded-xl border border-blue-200 bg-blue-50/70 px-4 py-3 text-xs text-blue-950">
          <strong>Retrieval Status:</strong>{' '}
          {liveEnabled
            ? 'Live external regulatory search + local RAG corpus active.'
            : 'Using FinGuard AI’s local curated regulatory RAG corpus (live external search API disabled). No citations or URLs are ever fabricated.'}
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="relative flex-1 min-w-[240px]">
            <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
            <Input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search RBI, SEBI, crypto tax, DICGC, inflation, APR..."
              className="pl-9"
            />
          </div>
          <select
            value={jurisdiction}
            onChange={(e) => setJurisdiction(e.target.value)}
            className="h-10 rounded-lg border border-slate-300 bg-white px-3 text-sm text-slate-700"
          >
            <option value="All">All Jurisdictions</option>
            <option value="India">India (RBI / SEBI / GoI)</option>
            <option value="International">International (IMF / OECD / SEC)</option>
          </select>
        </div>

        {loading ? (
          <div className="text-sm text-slate-500">Loading authoritative knowledge documents...</div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {sources.map((src) => (
              <Card key={src.id}>
                <CardHeader>
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-800">
                      <ShieldCheck className="h-3 w-3" /> {src.credibility_tier}
                    </span>
                    <span className="font-mono text-xs font-bold text-slate-700">
                      Score {src.credibility_score.toFixed(1)}/100
                    </span>
                  </div>
                  <CardTitle className="pt-1 text-base">{src.title}</CardTitle>
                  <p className="text-xs text-slate-500">
                    {src.publisher} • {src.jurisdiction} • {src.category} • {src.publication_date}
                  </p>
                </CardHeader>
                <CardContent className="space-y-3 text-xs">
                  <p className="leading-relaxed text-slate-700">{src.content}</p>
                  {src.key_facts.length > 0 && (
                    <ul className="list-disc pl-4 space-y-1 text-slate-600">
                      {src.key_facts.map((kf, i) => (
                        <li key={i}>{kf}</li>
                      ))}
                    </ul>
                  )}
                  <a
                    href={src.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 font-medium text-blue-600 hover:underline"
                  >
                    Official Portal ({src.source_url}) <ExternalLink className="h-3 w-3" />
                  </a>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}

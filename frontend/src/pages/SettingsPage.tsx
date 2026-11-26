import { CheckCircle2, Cpu, Database, Globe, AlertTriangle } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { AppShell } from '@/components/layout/AppShell';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/Card';

export function SettingsPage() {
  const { capabilities } = useAuth();

  return (
    <AppShell>
      <div className="mx-auto max-w-3xl space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">System Capabilities &amp; Settings</h1>
          <p className="text-sm text-slate-500">
            Live transparency report of configured AI providers, OCR/PDF engines, database backend, and retrieval channels.
          </p>
        </div>

        {capabilities && (
          <div className="space-y-4">
            {capabilities.configuration_message && (
              <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-950">
                <AlertTriangle className="h-4 w-4 shrink-0 text-amber-700 mt-0.5" />
                <div>
                  <div className="font-semibold">External LLM Key Not Configured</div>
                  <p className="mt-1 leading-relaxed">{capabilities.configuration_message}</p>
                </div>
              </div>
            )}

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-base">
                  <Cpu className="h-4 w-4 text-blue-600" /> AI &amp; Analytical Runtime
                </CardTitle>
                <CardDescription>Provider-independent engine resolution</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2 text-xs">
                <div className="flex justify-between border-b border-slate-100 py-2">
                  <span className="text-slate-600">Resolved Analysis Provider</span>
                  <span className="font-mono font-semibold text-slate-900">{capabilities.resolved_ai_provider}</span>
                </div>
                <div className="flex justify-between border-b border-slate-100 py-2">
                  <span className="text-slate-600">External LLM Active</span>
                  <span className="inline-flex items-center gap-1 font-medium">
                    {capabilities.is_external_llm_active ? (
                      <>
                        <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" /> Yes
                      </>
                    ) : (
                      'No (Deterministic Math + Local RAG Mode)'
                    )}
                  </span>
                </div>
                <div className="flex justify-between border-b border-slate-100 py-2">
                  <span className="text-slate-600">OCR Engine</span>
                  <span className="font-mono text-slate-800">{String(capabilities.supported_inputs.image_ocr)}</span>
                </div>
                <div className="flex justify-between border-b border-slate-100 py-2">
                  <span className="text-slate-600">PDF &amp; Document Parser</span>
                  <span className="font-mono text-slate-800">{String(capabilities.supported_inputs.pdf_and_text_docs)}</span>
                </div>
                <div className="flex justify-between py-2">
                  <span className="text-slate-600">Max Upload Limit</span>
                  <span className="font-mono text-slate-800">{capabilities.max_upload_size_mb} MB</span>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-base">
                  <Globe className="h-4 w-4 text-emerald-600" /> Evidence Retrieval &amp; Database
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-xs">
                <div className="flex justify-between border-b border-slate-100 py-2">
                  <span className="text-slate-600">Search Provider</span>
                  <span className="font-mono text-slate-800">{capabilities.search_provider}</span>
                </div>
                <div className="flex justify-between border-b border-slate-100 py-2">
                  <span className="text-slate-600">Live Web Search Active</span>
                  <span className="font-medium text-slate-800">
                    {capabilities.live_search_configured ? 'Enabled (Tavily)' : 'Local Curated Regulatory RAG Corpus'}
                  </span>
                </div>
                <div className="flex justify-between py-2">
                  <span className="flex items-center gap-1.5 text-slate-600">
                    <Database className="h-3.5 w-3.5" /> Database Dialect
                  </span>
                  <span className="font-mono font-semibold text-slate-900">{capabilities.database_dialect}</span>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </AppShell>
  );
}

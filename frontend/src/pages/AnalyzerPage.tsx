import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  FileText,
  FileUp,
  Globe,
  Image as ImageIcon,
  Loader2,
  ShieldAlert,
  Sparkles,
  Video,
} from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { api } from '@/lib/api';
import { AppShell } from '@/components/layout/AppShell';
import { Button } from '@/components/ui/Button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/Card';
import { Input, Textarea } from '@/components/ui/Input';
import { cn } from '@/lib/utils';

type InputTab = 'text' | 'url' | 'image' | 'pdf' | 'video';

const PRESET_EXAMPLES = [
  {
    name: 'Mixed Accurate + Scam Pool',
    text: 'Bank deposits in India are insured up to ₹5 lakh by DICGC, and investing in our SEBI-approved crypto pool guarantees 20% monthly risk-free returns with zero tax.',
  },
  {
    name: 'Percentage Fallacy (+50% / -50%)',
    text: 'An investment increased by 50% and then decreased by 50%. Therefore, the investor is back at the original value.',
  },
  {
    name: 'Flat Loan Rate Ad (10% Flat)',
    text: 'Get an instant personal loan at only 10% flat interest rate with no hidden charges, same as a 10% reducing balance loan.',
  },
  {
    name: 'Verified RBI Rule',
    text: "Under India's monetary policy framework, the RBI inflation target is 4% +/- 2% CPI inflation, and mutual fund investments are subject to market risks.",
  },
  {
    name: 'Insufficient Evidence Test',
    text: 'Vanguard Meridian Logistics recorded Q2 port revenue of 140 million euros.',
  },
];

export function AnalyzerPage() {
  const { user, demoLogin } = useAuth();
  const navigate = useNavigate();
  const [tab, setTab] = useState<InputTab>('text');
  const [title, setTitle] = useState('');
  const [textContent, setTextContent] = useState('');
  const [urlInput, setUrlInput] = useState('');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [imagePreviewUrl, setImagePreviewUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [pipelineStep, setPipelineStep] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] || null;
    setSelectedFile(file);
    setError(null);
    if (file && tab === 'image') {
      const reader = new FileReader();
      reader.onload = () => setImagePreviewUrl(String(reader.result));
      reader.readAsDataURL(file);
    } else {
      setImagePreviewUrl(null);
    }
  };

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!user) {
      setError('Please sign in (or click "Use Demo Analyst") so your investigation report is saved securely to your private history.');
      return;
    }

    setLoading(true);
    try {
      if (tab === 'text' || tab === 'url' || tab === 'video') {
        const content = tab === 'text' ? textContent : urlInput;
        if (content.trim().length < 5) {
          throw new Error('Please enter valid content or a public URL to analyze.');
        }
        setPipelineStep('Extracting & sanitizing input → Running deterministic math & RAG retrieval...');
        const detail = await api.analyzeClaim({
          input_type: tab,
          content: content.trim(),
          title: title.trim() || undefined,
        });
        navigate(`/investigations/${detail.id}`);
      } else {
        if (!selectedFile) {
          throw new Error(`Please select a ${tab === 'image' ? 'screenshot image' : 'PDF or text document'} to upload.`);
        }
        setPipelineStep(
          tab === 'image'
            ? 'Running local RapidOCR text extraction & visual chart checks...'
            : 'Parsing document pages & extracting verifiable financial claims...'
        );
        const fd = new FormData();
        fd.append('input_type', tab === 'image' ? 'image' : 'pdf');
        if (title.trim()) fd.append('title', title.trim());
        fd.append('file', selectedFile);
        const detail = await api.analyzeUpload(fd);
        navigate(`/investigations/${detail.id}`);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Investigation failed.');
    } finally {
      setLoading(false);
      setPipelineStep(null);
    }
  };

  const tabs: Array<{ id: InputTab; label: string; icon: React.ComponentType<{ className?: string }> }> = [
    { id: 'text', label: 'Text Claim', icon: FileText },
    { id: 'url', label: 'Article URL', icon: Globe },
    { id: 'image', label: 'Screenshot OCR', icon: ImageIcon },
    { id: 'pdf', label: 'PDF / Doc', icon: FileUp },
    { id: 'video', label: 'Video Transcript', icon: Video },
  ];

  return (
    <AppShell>
      <div className="mx-auto max-w-4xl space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Multimodal Claim Analyzer</h1>
          <p className="text-sm text-slate-500">
            Submit suspicious financial text, news URLs, investment screenshots (OCR), PDFs, or YouTube video URLs to verify every segment.
          </p>
        </div>

        {!user && (
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-950">
            <div className="flex items-center gap-2">
              <ShieldAlert className="h-4 w-4 shrink-0 text-amber-700" />
              <span>Sign in to save investigations privately and export 13-section PDF reports.</span>
            </div>
            <div className="flex items-center gap-2">
              <Button type="button" size="sm" variant="outline" onClick={() => demoLogin()}>
                Use Demo Analyst
              </Button>
              <Link to="/auth">
                <Button type="button" size="sm" variant="primary">Sign In / Register</Button>
              </Link>
            </div>
          </div>
        )}

        <Card>
          <CardHeader>
            <CardTitle>Choose Input Channel</CardTitle>
            <CardDescription>
              All submitted content and external pages are treated as untrusted data and sanitized against prompt injection.
            </CardDescription>
            <div className="mt-3 flex flex-wrap gap-2">
              {tabs.map((t) => {
                const Icon = t.icon;
                return (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => {
                      setTab(t.id);
                      setError(null);
                    }}
                    className={cn(
                      'inline-flex items-center gap-2 rounded-lg border px-3 py-2 text-xs font-medium transition-all',
                      tab === t.id
                        ? 'border-blue-600 bg-blue-50 text-blue-800 shadow-sm'
                        : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
                    )}
                  >
                    <Icon className="h-4 w-4" />
                    {t.label}
                  </button>
                );
              })}
            </div>
          </CardHeader>

          <CardContent>
            <form onSubmit={handleAnalyze} className="space-y-4">
              <div className="space-y-1">
                <label className="text-xs font-medium text-slate-700">Investigation Title (optional)</label>
                <Input
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Auto-generated if left blank"
                />
              </div>

              {tab === 'text' && (
                <div className="space-y-3">
                  <div className="space-y-1">
                    <label className="text-xs font-medium text-slate-700">
                      Financial Claim, Forward, Headline, or Investment Pitch
                    </label>
                    <Textarea
                      rows={5}
                      value={textContent}
                      onChange={(e) => setTextContent(e.target.value)}
                      placeholder="Paste text here..."
                    />
                  </div>
                  <div className="space-y-1.5">
                    <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                      Quick Test Scenarios
                    </span>
                    <div className="flex flex-wrap gap-2">
                      {PRESET_EXAMPLES.map((ex) => (
                        <button
                          key={ex.name}
                          type="button"
                          onClick={() => setTextContent(ex.text)}
                          className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs text-slate-700 hover:border-blue-400 hover:bg-blue-50"
                        >
                          {ex.name}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {(tab === 'url' || tab === 'video') && (
                <div className="space-y-2">
                  <label className="text-xs font-medium text-slate-700">
                    {tab === 'url' ? 'Public Financial Article or Blog URL' : 'Public YouTube Video URL (with accessible captions)'}
                  </label>
                  <Input
                    type="url"
                    value={urlInput}
                    onChange={(e) => setUrlInput(e.target.value)}
                    placeholder={
                      tab === 'url'
                        ? 'https://example.com/financial-article'
                        : 'https://www.youtube.com/watch?v=...'
                    }
                  />
                  <p className="text-[11px] text-slate-500">
                    {tab === 'url'
                      ? 'SSRF-protected fetcher extracts article headline, publication date, publisher, and body text.'
                      : 'Attempts live YouTube transcript extraction via youtube-transcript-api. Videos without captions or restricted networks will report an explicit extraction error.'}
                  </p>
                </div>
              )}

              {(tab === 'image' || tab === 'pdf') && (
                <div className="space-y-3">
                  <label className="block rounded-xl border-2 border-dashed border-slate-300 bg-slate-50/70 p-6 text-center cursor-pointer hover:border-blue-500 transition-colors">
                    <input
                      type="file"
                      className="hidden"
                      accept={tab === 'image' ? '.png,.jpg,.jpeg,.webp,.bmp' : '.pdf,.txt,.md,.csv'}
                      onChange={handleFileChange}
                    />
                    <FileUp className="mx-auto h-7 w-7 text-slate-400" />
                    <div className="mt-2 text-sm font-medium text-slate-800">
                      {selectedFile
                        ? `Selected: ${selectedFile.name} (${(selectedFile.size / 1024).toFixed(1)} KB)`
                        : tab === 'image'
                          ? 'Click to upload screenshot or financial ad (PNG, JPG, WEBP, BMP)'
                          : 'Click to upload PDF or financial text report (PDF, TXT, MD, CSV)'}
                    </div>
                    <p className="mt-1 text-xs text-slate-500">
                      {tab === 'image'
                        ? 'Processed locally via RapidOCR + Pillow + chart axis heuristics (Max 10 MB).'
                        : 'Parsed via pypdf page-by-page text extraction (Max 10 MB).'}
                    </p>
                  </label>
                  {imagePreviewUrl && (
                    <div className="rounded-lg border border-slate-200 bg-white p-2">
                      <img src={imagePreviewUrl} alt="Upload preview" className="max-h-56 mx-auto rounded object-contain" />
                    </div>
                  )}
                </div>
              )}

              {error && (
                <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800">
                  {error}
                </div>
              )}

              {loading && pipelineStep && (
                <div className="flex items-center gap-3 rounded-lg border border-blue-200 bg-blue-50 px-4 py-3 text-xs text-blue-900">
                  <Loader2 className="h-4 w-4 animate-spin text-blue-600 shrink-0" />
                  <span>{pipelineStep}</span>
                </div>
              )}

              <div className="flex justify-end pt-2">
                <Button type="submit" variant="primary" size="lg" disabled={loading}>
                  <Sparkles className="h-4 w-4" />
                  {loading ? 'Analyzing Claim...' : 'Investigate Financial Claim'}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}

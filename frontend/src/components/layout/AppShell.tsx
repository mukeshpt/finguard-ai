import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  Activity,
  BookOpen,
  Bookmark,
  Compass,
  FileSearch,
  History,
  Info,
  LogIn,
  LogOut,
  Menu,
  Settings,
  ShieldAlert,
  ShieldCheck,
  UserCircle,
  X,
} from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/Button';

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, logout, capabilities } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const navItems = [
    { to: '/dashboard', label: 'Dashboard', icon: Activity },
    { to: '/analyzer', label: 'Claim Analyzer', icon: FileSearch },
    { to: '/evidence', label: 'Evidence Explorer', icon: Compass },
    { to: '/history', label: 'Investigation History', icon: History },
    { to: '/saved', label: 'Saved Reports', icon: Bookmark },
    { to: '/profile', label: 'Profile', icon: UserCircle },
    { to: '/settings', label: 'Settings', icon: Settings },
    { to: '/about', label: 'How It Works', icon: BookOpen },
    { to: '/privacy', label: 'Privacy Policy', icon: Info },
  ];

  const handleLogout = async () => {
    await logout();
    navigate('/auth');
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      {/* Top Navbar */}
      <header className="sticky top-0 z-40 border-b border-slate-200 bg-navy-950 text-white">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileOpen(!mobileOpen)}
              className="rounded-md p-1.5 text-slate-300 hover:bg-slate-800 lg:hidden"
              aria-label="Toggle navigation menu"
            >
              {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
            <Link to="/" className="flex items-center gap-2.5 font-semibold tracking-tight">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-600 text-white shadow-sm">
                <ShieldCheck className="h-4 w-4" />
              </span>
              <span className="text-base">FinGuard AI</span>
              <span className="hidden rounded bg-slate-800 px-1.5 py-0.5 text-[10px] font-mono uppercase tracking-wider text-blue-300 sm:inline">
                Verifier
              </span>
            </Link>
          </div>

          <div className="flex items-center gap-3">
            {capabilities && (
              <Link
                to="/settings"
                className="hidden md:inline-flex items-center gap-1.5 rounded-full border border-slate-700 bg-slate-900 px-2.5 py-1 text-xs text-slate-300 hover:border-slate-500"
              >
                <span
                  className={cn(
                    'h-2 w-2 rounded-full',
                    capabilities.is_external_llm_active ? 'bg-emerald-400' : 'bg-amber-400'
                  )}
                />
                {capabilities.is_external_llm_active
                  ? `LLM Active (${capabilities.resolved_ai_provider})`
                  : 'Deterministic Math + Local RAG Mode'}
              </Link>
            )}

            {user ? (
              <div className="flex items-center gap-2">
                <span className="hidden text-xs text-slate-300 sm:inline">
                  {user.name}
                  {user.email === 'demo@finguard.ai' && (
                    <span className="ml-1.5 rounded bg-amber-500/20 px-1.5 py-0.5 text-[10px] text-amber-300">
                      DEMO
                    </span>
                  )}
                </span>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleLogout}
                  className="text-slate-300 hover:bg-slate-800 hover:text-white"
                >
                  <LogOut className="h-4 w-4" />
                  <span className="hidden sm:inline">Sign out</span>
                </Button>
              </div>
            ) : (
              <Link to="/auth">
                <Button variant="primary" size="sm">
                  <LogIn className="h-4 w-4" />
                  Sign in
                </Button>
              </Link>
            )}
          </div>
        </div>
      </header>

      {/* Capability transparency bar when external LLM key is absent */}
      {capabilities && !capabilities.is_external_llm_active && (
        <div className="border-b border-amber-200 bg-amber-50/90 px-4 py-1.5 text-xs text-amber-900">
          <div className="mx-auto flex max-w-7xl items-center justify-between gap-2">
            <span className="flex items-center gap-1.5">
              <ShieldAlert className="h-3.5 w-3.5 shrink-0 text-amber-700" />
              <span>
                <strong>Transparent Mode Notice:</strong> Running in Deterministic Python Math + Local Regulatory RAG Mode (no external LLM API key configured). Configure{' '}
                <code className="rounded bg-amber-100 px-1 font-mono">GEMINI_API_KEY</code> or{' '}
                <code className="rounded bg-amber-100 px-1 font-mono">OPENAI_API_KEY</code> in{' '}
                <code className="rounded bg-amber-100 px-1 font-mono">.env</code> to enable live LLM synthesis.
              </span>
            </span>
            <Link to="/settings" className="shrink-0 font-medium underline hover:text-amber-950">
              System Status
            </Link>
          </div>
        </div>
      )}

      <div className="mx-auto flex w-full max-w-7xl flex-1 gap-6 px-4 py-6 sm:px-6">
        {/* Sidebar Desktop */}
        <aside className="hidden w-56 shrink-0 lg:block">
          <nav className="sticky top-20 space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active = location.pathname === item.to || location.pathname.startsWith(item.to + '/');
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  className={cn(
                    'flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                    active
                      ? 'bg-slate-900 text-white shadow-sm'
                      : 'text-slate-600 hover:bg-slate-200/60 hover:text-slate-900'
                  )}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </aside>

        {/* Mobile Drawer */}
        {mobileOpen && (
          <div className="fixed inset-0 z-50 flex lg:hidden">
            <div className="fixed inset-0 bg-slate-950/50" onClick={() => setMobileOpen(false)} />
            <div className="relative z-10 w-64 bg-white p-4 shadow-xl">
              <div className="mb-4 flex items-center justify-between">
                <span className="font-semibold text-slate-900">FinGuard AI</span>
                <button type="button" onClick={() => setMobileOpen(false)} className="p-1 text-slate-500">
                  <X className="h-5 w-5" />
                </button>
              </div>
              <nav className="space-y-1">
                {navItems.map((item) => {
                  const Icon = item.icon;
                  const active = location.pathname === item.to;
                  return (
                    <Link
                      key={item.to}
                      to={item.to}
                      onClick={() => setMobileOpen(false)}
                      className={cn(
                        'flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium',
                        active ? 'bg-slate-900 text-white' : 'text-slate-600 hover:bg-slate-100'
                      )}
                    >
                      <Icon className="h-4 w-4" />
                      {item.label}
                    </Link>
                  );
                })}
              </nav>
            </div>
          </div>
        )}

        {/* Main Content */}
        <main className="min-w-0 flex-1">{children}</main>
      </div>

      {/* Persistent Disclaimer Footer */}
      <footer className="border-t border-slate-200 bg-white py-5 text-xs text-slate-500">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-3 px-4 sm:flex-row sm:items-center sm:px-6">
          <p className="max-w-3xl leading-relaxed">
            <strong>Disclaimer:</strong> FinGuard AI provides informational and analytical assistance. Its assessments may contain errors and should not be treated as financial, investment, tax, or legal advice. Always independently verify important financial information using authoritative sources.
          </p>
          <div className="flex shrink-0 items-center gap-4">
            <Link to="/about" className="hover:text-slate-900">How It Works</Link>
            <Link to="/privacy" className="hover:text-slate-900">Privacy</Link>
            <Link to="/evidence" className="hover:text-slate-900">Sources</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}

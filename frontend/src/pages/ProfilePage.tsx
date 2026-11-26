import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { KeyRound, Save, UserCircle } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { api } from '@/lib/api';
import { formatDate } from '@/lib/utils';
import { AppShell } from '@/components/layout/AppShell';
import { Button } from '@/components/ui/Button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';

export function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const [name, setName] = useState(user?.name || '');
  const [provider, setProvider] = useState(user?.preferred_ai_provider || 'auto');
  const [savedMsg, setSavedMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [stats, setStats] = useState<{
    total_investigations: number;
    saved_investigations: number;
    total_claims_checked: number;
    total_reports: number;
    active_sessions: number;
  } | null>(null);

  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [pwMsg, setPwMsg] = useState<string | null>(null);
  const [pwError, setPwError] = useState<string | null>(null);

  useEffect(() => {
    if (user) {
      setName(user.name);
      setProvider(user.preferred_ai_provider);
      api.getAccountStats().then(setStats).catch(() => null);
    }
  }, [user]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedMsg(null);
    setError(null);
    try {
      await api.updateProfile({ name, preferred_ai_provider: provider });
      await refreshUser();
      setSavedMsg('Profile preferences updated.');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to update profile');
    }
  };

  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwMsg(null);
    setPwError(null);
    try {
      const res = await api.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      });
      setPwMsg(res.message);
      setCurrentPassword('');
      setNewPassword('');
    } catch (err) {
      setPwError(err instanceof Error ? err.message : 'Unable to update password');
    }
  };

  return (
    <AppShell>
      <div className="mx-auto max-w-3xl space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">User Profile</h1>
          <p className="text-sm text-slate-500">
            Manage your analyst identity, personal workspace statistics, and security credentials.
          </p>
        </div>

        {!user ? (
          <div className="rounded-xl border border-amber-200 bg-amber-50 p-5 text-sm text-amber-900">
            Please <Link to="/auth" className="font-semibold underline">sign in</Link> to view or update your profile.
          </div>
        ) : (
          <>
            {stats && (
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                <Card>
                  <CardContent className="pt-4">
                    <div className="text-[11px] text-slate-500">Investigations</div>
                    <div className="mt-1 font-mono text-xl font-bold text-slate-900">{stats.total_investigations}</div>
                  </CardContent>
                </Card>
                <Card>
                  <CardContent className="pt-4">
                    <div className="text-[11px] text-slate-500">Claims Checked</div>
                    <div className="mt-1 font-mono text-xl font-bold text-blue-700">{stats.total_claims_checked}</div>
                  </CardContent>
                </Card>
                <Card>
                  <CardContent className="pt-4">
                    <div className="text-[11px] text-slate-500">Saved Reports</div>
                    <div className="mt-1 font-mono text-xl font-bold text-emerald-700">{stats.saved_investigations}</div>
                  </CardContent>
                </Card>
                <Card>
                  <CardContent className="pt-4">
                    <div className="text-[11px] text-slate-500">Active Sessions</div>
                    <div className="mt-1 font-mono text-xl font-bold text-slate-800">{stats.active_sessions}</div>
                  </CardContent>
                </Card>
              </div>
            )}

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <UserCircle className="h-5 w-5 text-blue-600" />
                  {user.name}
                </CardTitle>
                <CardDescription>
                  {user.email} • Role: {user.role} • Member since {formatDate(user.created_at)}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSave} className="space-y-4">
                  <div className="space-y-1">
                    <label className="text-xs font-medium text-slate-700">Display Name</label>
                    <Input value={name} onChange={(e) => setName(e.target.value)} required />
                  </div>
                  <div className="space-y-1">
                    <label className="text-xs font-medium text-slate-700">Preferred AI Provider Mode</label>
                    <select
                      value={provider}
                      onChange={(e) => setProvider(e.target.value as typeof provider)}
                      className="h-10 w-full rounded-lg border border-slate-300 bg-white px-3 text-sm text-slate-800"
                    >
                      <option value="auto">Auto (Use Gemini/OpenAI if key present, else Deterministic RAG)</option>
                      <option value="gemini">Google Gemini API</option>
                      <option value="openai">OpenAI API</option>
                      <option value="heuristic">Deterministic Math + Local RAG Only</option>
                    </select>
                  </div>
                  {savedMsg && <p className="text-xs text-emerald-700 font-medium">{savedMsg}</p>}
                  {error && <p className="text-xs text-rose-700 font-medium">{error}</p>}
                  <Button type="submit" variant="primary">
                    <Save className="h-4 w-4" /> Save Changes
                  </Button>
                </form>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-base">
                  <KeyRound className="h-4 w-4 text-slate-700" /> Password Security
                </CardTitle>
                <CardDescription>
                  {user.email === 'demo@finguard.ai'
                    ? 'Demo analyst credentials are read-only. Register a personal account to customize your password.'
                    : 'Update your account password (salted scrypt derivation).'}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <form onSubmit={handlePasswordChange} className="space-y-3">
                  <div className="grid gap-3 sm:grid-cols-2">
                    <div className="space-y-1">
                      <label className="text-xs font-medium text-slate-700">Current Password</label>
                      <Input
                        type="password"
                        value={currentPassword}
                        onChange={(e) => setCurrentPassword(e.target.value)}
                        disabled={user.email === 'demo@finguard.ai'}
                        required
                      />
                    </div>
                    <div className="space-y-1">
                      <label className="text-xs font-medium text-slate-700">New Password (8+ chars)</label>
                      <Input
                        type="password"
                        minLength={8}
                        value={newPassword}
                        onChange={(e) => setNewPassword(e.target.value)}
                        disabled={user.email === 'demo@finguard.ai'}
                        required
                      />
                    </div>
                  </div>
                  {pwMsg && <p className="text-xs text-emerald-700 font-medium">{pwMsg}</p>}
                  {pwError && <p className="text-xs text-rose-700 font-medium">{pwError}</p>}
                  <Button type="submit" variant="outline" disabled={user.email === 'demo@finguard.ai'}>
                    Update Password
                  </Button>
                </form>
              </CardContent>
            </Card>
          </>
        )}
      </div>
    </AppShell>
  );
}

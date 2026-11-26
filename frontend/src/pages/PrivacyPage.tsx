import { Lock } from 'lucide-react';
import { AppShell } from '@/components/layout/AppShell';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card';

export function PrivacyPage() {
  return (
    <AppShell>
      <div className="mx-auto max-w-3xl space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Privacy Policy &amp; Security Controls</h1>
          <p className="text-sm text-slate-500">How FinGuard AI handles uploaded documents, external URLs, and user records.</p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <Lock className="h-4 w-4 text-blue-600" /> Data Isolation &amp; Security Architecture
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-xs leading-relaxed text-slate-700">
            <p>
              <strong>1. Private Investigation Ownership:</strong> Every user’s submitted investigations and generated reports are strictly scoped to their authenticated account. Other users cannot inspect, modify, or delete your private records unless you explicitly generate a shareable link.
            </p>
            <p>
              <strong>2. Untrusted Input Hardening:</strong> Text from external URLs, uploaded PDFs, and OCR screenshots is sanitized for control characters and prompt-injection directives before processing. Uploaded images and PDFs are validated via file size limits and binary magic bytes.
            </p>
            <p>
              <strong>3. SSRF Prevention:</strong> Outbound URL fetches validate scheme, hostname, and resolved IP addresses to block requests to localhost, loopback, or private internal network ranges.
            </p>
            <p>
              <strong>4. Credential &amp; Password Protection:</strong> Passwords are hashed using per-user salted <code className="font-mono">scrypt</code> key derivation, API keys remain exclusively on the backend server environment, and logout revokes active session tokens server-side.
            </p>
            <p>
              <strong>5. Financial Privacy Guidance:</strong> Do not upload bank account numbers, Aadhaar numbers, PAN cards, passwords, or private tax returns. FinGuard AI is designed for verifying public or circulated financial claims.
            </p>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}

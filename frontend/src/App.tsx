import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from '@/contexts/AuthContext';
import { LandingPage } from '@/pages/LandingPage';
import { AuthPage } from '@/pages/AuthPage';
import { DashboardPage } from '@/pages/DashboardPage';
import { AnalyzerPage } from '@/pages/AnalyzerPage';
import { InvestigationDetailPage } from '@/pages/InvestigationDetailPage';
import { EvidenceExplorerPage } from '@/pages/EvidenceExplorerPage';
import { HistoryPage } from '@/pages/HistoryPage';
import { SavedReportsPage } from '@/pages/SavedReportsPage';
import { ProfilePage } from '@/pages/ProfilePage';
import { AboutPage } from '@/pages/AboutPage';
import { PrivacyPage } from '@/pages/PrivacyPage';
import { SettingsPage } from '@/pages/SettingsPage';
import { SharedReportPage } from '@/pages/SharedReportPage';

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/auth" element={<AuthPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/analyzer" element={<AnalyzerPage />} />
          <Route path="/investigations/:id" element={<InvestigationDetailPage />} />
          <Route path="/evidence" element={<EvidenceExplorerPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/saved" element={<SavedReportsPage />} />
          <Route path="/profile" element={<ProfilePage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/privacy" element={<PrivacyPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/shared/:shareToken" element={<SharedReportPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;

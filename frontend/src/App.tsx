import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AppLayout } from './components/layout/AppLayout';
import { Dashboard } from './pages/Dashboard';
import { Plants } from './pages/Plants';
import { EquipmentPage } from './pages/Equipment';
import { EquipmentDetailPage } from './pages/EquipmentDetail';
import { ImportPage } from './pages/Import';
import { ResearchPage } from './pages/Research';
import { AgentsPage } from './pages/Agents';
import { AlertsPage } from './pages/Alerts';
import { ReportsPage } from './pages/Reports';
import { SettingsPage } from './pages/Settings';
import { Login } from './pages/Login';

const queryClient = new QueryClient();

export const App: React.FC = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />

          <Route path="/" element={<AppLayout />}>
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="plants" element={<Plants />} />
            <Route path="equipment" element={<EquipmentPage />} />
            <Route path="equipment/:id" element={<EquipmentDetailPage />} />
            <Route path="import" element={<ImportPage />} />
            <Route path="research" element={<ResearchPage />} />
            <Route path="agents" element={<AgentsPage />} />
            <Route path="alerts" element={<AlertsPage />} />
            <Route path="reports" element={<ReportsPage />} />
            <Route path="settings" element={<SettingsPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
};

export default App;

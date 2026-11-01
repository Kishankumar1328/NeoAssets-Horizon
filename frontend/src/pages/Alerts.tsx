import React, { useEffect, useState } from 'react';
import { Bell, ShieldAlert, CheckCircle2, AlertTriangle, ArrowRight, Check, XCircle } from 'lucide-react';
import { alertsApi } from '../services/api';
import { Alert } from '../types';

export const AlertsPage: React.FC = () => {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [filterStatus, setFilterStatus] = useState<string>('ALL');

  const loadAlerts = async () => {
    setLoading(true);
    try {
      const data = await alertsApi.list({
        status: filterStatus !== 'ALL' ? filterStatus : undefined,
      });
      setAlerts(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAlerts();
  }, [filterStatus]);

  const handleAction = async (id: string, action: 'acknowledge' | 'resolve' | 'dismiss') => {
    try {
      await alertsApi.takeAction(id, action);
      await loadAlerts();
    } catch (e) {
      console.error(e);
    }
  };

  const criticalCount = alerts.filter((a) => a.severity === 'CRITICAL').length;
  const highCount = alerts.filter((a) => a.severity === 'HIGH').length;

  return (
    <div className="space-y-6 max-w-[1520px] mx-auto pb-12">
      {/* 1. Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-[#202023]">
            Alerts
          </h1>
          <p className="text-sm text-zinc-500 font-medium mt-0.5">
            Equipment lifecycle risks and deadline warnings requiring attention
          </p>
        </div>

        {/* Status Filter Pills */}
        <div className="flex items-center gap-1.5 overflow-x-auto">
          {['ALL', 'OPEN', 'ACKNOWLEDGED', 'RESOLVED'].map((st) => (
            <button
              key={st}
              onClick={() => setFilterStatus(st)}
              className={`px-4 py-2 rounded-full text-xs font-bold transition-all cursor-pointer whitespace-nowrap ${
                filterStatus === st
                  ? 'bg-[#202023] text-white shadow-sm'
                  : 'bg-zinc-100 text-zinc-600 hover:bg-zinc-200 border border-transparent'
              }`}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      {/* 2. Top Summary KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex items-center justify-between">
          <div>
            <div className="text-xs font-bold text-zinc-400 uppercase tracking-wider">Total Active Alerts</div>
            <div className="text-3xl font-black text-[#202023] mt-1">{alerts.length}</div>
          </div>
          <div className="p-3 rounded-2xl bg-zinc-100 text-[#202023]">
            <Bell className="w-5 h-5" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-[24px] border border-red-200/80 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex items-center justify-between">
          <div>
            <div className="text-xs font-bold text-red-500 uppercase tracking-wider">Critical Urgency</div>
            <div className="text-3xl font-black text-red-600 mt-1">{criticalCount}</div>
          </div>
          <div className="p-3 rounded-2xl bg-red-50 text-red-600">
            <AlertTriangle className="w-5 h-5" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex items-center justify-between">
          <div>
            <div className="text-xs font-bold text-zinc-500 uppercase tracking-wider">High Priority</div>
            <div className="text-3xl font-black text-[#202023] mt-1">{highCount}</div>
          </div>
          <div className="p-3 rounded-2xl bg-[#B8AEF5]/20 text-[#6754d6]">
            <ShieldAlert className="w-5 h-5" />
          </div>
        </div>
      </div>

      {/* 3. Alerts Feed List */}
      <div className="space-y-4">
        {alerts.length === 0 ? (
          <div className="bg-white rounded-[24px] border border-[#E2E4EA]/60 p-12 text-center text-zinc-400 text-xs shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] font-medium">
            No active risk alerts recorded. All industrial plant systems are operating within lifecycle thresholds.
          </div>
        ) : (
          alerts.map((alert) => (
            <div
              key={alert.id}
              className={`bg-white rounded-[24px] border p-6 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] hover:shadow-md transition-all flex flex-col sm:flex-row sm:items-center justify-between gap-4 ${
                alert.severity === 'CRITICAL' ? 'border-red-200 bg-red-50/10' : 'border-[#E2E4EA]/60'
              }`}
            >
              <div className="flex items-start gap-4">
                <div
                  className={`p-3 rounded-2xl shrink-0 ${
                    alert.severity === 'CRITICAL'
                      ? 'bg-red-50 text-red-600'
                      : 'bg-zinc-100 text-[#202023]'
                  }`}
                >
                  <AlertTriangle className="w-5 h-5" />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <span
                      className={`px-3 py-0.5 rounded-full text-[10px] font-black tracking-wider ${
                        alert.severity === 'CRITICAL'
                          ? 'bg-red-100 text-red-800'
                          : 'bg-[#D8FF3E]/30 text-[#202023]'
                      }`}
                    >
                      {alert.severity}
                    </span>
                    <h3 className="text-sm font-extrabold text-[#202023]">{alert.title}</h3>
                  </div>
                  <p className="text-xs text-zinc-600 mt-1 font-medium">{alert.message}</p>
                  <div className="flex items-center gap-3 text-[11px] text-zinc-400 mt-2 font-medium">
                    <span>Plant: {alert.plant_name || 'Plant A'}</span>
                    <span>•</span>
                    <span>Target: {alert.equipment_model || 'Emerson C300 Controller'}</span>
                    <span>•</span>
                    <span>Triggered: {new Date(alert.created_at).toLocaleDateString()}</span>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-2 shrink-0">
                {alert.status === 'OPEN' && (
                  <button
                    onClick={() => handleAction(alert.id, 'acknowledge')}
                    className="px-4 py-2 rounded-full bg-white hover:bg-zinc-100 text-[#202023] border border-zinc-200 text-xs font-bold transition-colors cursor-pointer"
                  >
                    Acknowledge
                  </button>
                )}
                {alert.status !== 'RESOLVED' && (
                  <button
                    onClick={() => handleAction(alert.id, 'resolve')}
                    className="px-4 py-2 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-xs transition-all cursor-pointer flex items-center gap-1.5 hover:scale-[1.02]"
                  >
                    <Check className="w-3.5 h-3.5 text-[#D8FF3E]" /> Resolve
                  </button>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

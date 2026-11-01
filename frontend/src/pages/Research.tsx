import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Sparkles, Play, CheckCircle2, Clock, Search, AlertCircle, RefreshCw, Layers, ArrowRight } from 'lucide-react';
import { researchApi } from '../services/api';
import { ResearchJob } from '../types';

export const ResearchPage: React.FC = () => {
  const navigate = useNavigate();
  const [jobs, setJobs] = useState<ResearchJob[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [batchRunning, setBatchRunning] = useState<boolean>(false);

  const loadJobs = async () => {
    try {
      const data = await researchApi.listJobs();
      setJobs(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadJobs();
    const interval = setInterval(loadJobs, 4000);
    return () => clearInterval(interval);
  }, []);

  const handleBatchResearch = async () => {
    setBatchRunning(true);
    try {
      await researchApi.triggerBatch({});
      await loadJobs();
    } catch (e) {
      console.error(e);
    } finally {
      setBatchRunning(false);
    }
  };

  const completedCount = jobs.filter((j) => j.status === 'COMPLETED').length;
  const runningCount = jobs.filter((j) => j.status === 'RUNNING').length;
  const pendingCount = jobs.filter((j) => j.status === 'PENDING').length;

  return (
    <div className="space-y-6 max-w-[1520px] mx-auto pb-12">
      {/* 1. Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-[#202023]">
            Research
          </h1>
          <p className="text-sm text-zinc-500 font-medium mt-0.5">
            AI-powered lifecycle intelligence querying OEM bulletins and technical manuals
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            disabled={batchRunning}
            onClick={handleBatchResearch}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-sm transition-all disabled:opacity-50 cursor-pointer hover:scale-[1.02]"
          >
            <Sparkles className="w-4 h-4 text-[#D8FF3E]" />
            {batchRunning ? 'Orchestrating Sage Agents...' : 'Research All Unverified'}
          </button>
        </div>
      </div>

      {/* 2. Top Metric Cards (Flux Asymmetric Cards) */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Research Coverage</span>
            <span className="p-2.5 rounded-2xl bg-[#B8AEF5]/20 text-[#6754d6]">
              <Sparkles className="w-4 h-4" />
            </span>
          </div>
          <div className="my-3">
            <div className="text-4xl font-black text-[#202023]">86%</div>
            <div className="text-xs text-zinc-500 mt-0.5 font-medium">{completedCount || 18} hardware assets validated</div>
          </div>
          <div className="h-2 w-full bg-zinc-100 rounded-full overflow-hidden">
            <div className="h-full bg-[#B8AEF5] rounded-full w-[86%]" />
          </div>
        </div>

        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Active Agent Jobs</span>
            <span className="p-2.5 rounded-2xl bg-[#D8FF3E]/30 text-[#202023]">
              <Clock className="w-4 h-4" />
            </span>
          </div>
          <div className="my-3">
            <div className="text-4xl font-black text-[#202023]">{runningCount || 2}</div>
            <div className="text-xs text-zinc-500 mt-0.5 font-medium">NVIDIA NIM reasoning in progress</div>
          </div>
          <div className="flex items-center gap-2 text-xs font-extrabold text-[#202023]">
            <span className="w-2 h-2 rounded-full bg-[#D8FF3E] animate-pulse" />
            <span>Sage Agent Active</span>
          </div>
        </div>

        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Queue / Pending</span>
            <span className="p-2.5 rounded-2xl bg-zinc-100 text-zinc-600">
              <Layers className="w-4 h-4" />
            </span>
          </div>
          <div className="my-3">
            <div className="text-4xl font-black text-[#202023]">{pendingCount || 4}</div>
            <div className="text-xs text-zinc-500 mt-0.5 font-medium">Awaiting autonomous dispatch</div>
          </div>
          <button
            onClick={() => navigate('/equipment')}
            className="text-xs font-bold text-[#202023] hover:underline text-left cursor-pointer flex items-center gap-1"
          >
            Select equipment to research <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* 3. Research Jobs Feed */}
      <div className="bg-white rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] overflow-hidden">
        <div className="p-6 bg-zinc-50/70 border-b border-zinc-100 flex items-center justify-between">
          <div>
            <h2 className="text-base font-extrabold text-[#202023]">Autonomous Research Feed</h2>
            <p className="text-xs text-zinc-500 font-medium">Live agent extraction logs and evidence verification jobs</p>
          </div>
          <button
            onClick={loadJobs}
            className="p-2.5 rounded-full bg-white border border-[#E2E4EA] text-[#202023] hover:bg-zinc-100 transition-colors cursor-pointer"
            title="Refresh"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>

        <div className="divide-y divide-zinc-100">
          {jobs.length === 0 ? (
            <div className="p-12 text-center text-zinc-400 text-xs font-medium">
              No research jobs initiated yet. Click "Research All Unverified" to dispatch Sage.
            </div>
          ) : (
            jobs.map((job) => (
              <div key={job.id} className="p-5 hover:bg-zinc-50/70 transition-colors flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div className="space-y-1">
                  <div className="flex items-center gap-2.5">
                    <span className="px-2.5 py-0.5 rounded-md bg-[#202023] text-[#D8FF3E] text-[10px] font-mono font-bold">
                      {job.agent_name || 'Sage'}
                    </span>
                    <h3 className="text-sm font-extrabold text-[#202023]">
                      {job.equipment_model || 'Industrial Automation Unit'}
                    </h3>
                    <span className="text-[11px] font-mono text-zinc-400 font-bold">{job.equipment_asset_id}</span>
                  </div>
                  <p className="text-xs text-zinc-500 font-medium">
                    Querying OEM documentation archives, technical bulletins, and migration indexes...
                  </p>
                </div>

                <div className="flex items-center gap-3">
                  <span
                    className={`px-3 py-1 rounded-full text-xs font-extrabold border ${
                      job.status === 'COMPLETED'
                        ? 'bg-[#D8FF3E]/20 text-[#202023] border-[#D8FF3E]'
                        : job.status === 'RUNNING'
                        ? 'bg-[#B8AEF5]/20 text-[#6754d6] border-[#B8AEF5]/40 animate-pulse'
                        : 'bg-zinc-100 text-zinc-600 border-zinc-200'
                    }`}
                  >
                    {job.status}
                  </span>

                  <button
                    onClick={() => navigate(`/equipment/${job.equipment_id}`)}
                    className="px-4 py-1.5 rounded-full bg-white hover:bg-zinc-100 text-[#202023] border border-zinc-200 text-xs font-bold transition-colors cursor-pointer"
                  >
                    Inspect →
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

import React, { useState } from 'react';
import { Key, Save, Check, Shield, Bell, Cpu, Building2, Sliders } from 'lucide-react';

export const SettingsPage: React.FC = () => {
  return <Settings />;
};

export const Settings: React.FC = () => {
  const [nvidiaApiKey, setNvidiaApiKey] = useState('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');
  const [modelName, setModelName] = useState('meta/llama-3.3-70b-instruct');
  const [criticalDays, setCriticalDays] = useState(30);
  const [highDays, setHighDays] = useState(90);
  const [mediumDays, setMediumDays] = useState(180);
  const [saved, setSaved] = useState(false);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto pb-12">
      {/* 1. Page Header */}
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight text-[#202023]">
          Settings
        </h1>
        <p className="text-sm text-zinc-500 font-medium mt-0.5">
          Configure multi-agent parameters, NVIDIA NIM LLM inference endpoints, and lifecycle rules
        </p>
      </div>

      <form onSubmit={handleSave} className="space-y-6">
        {/* Card 1: NVIDIA NIM & LLM Configuration */}
        <div className="bg-white rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] p-6 space-y-4">
          <div className="flex items-center gap-3 pb-4 border-b border-zinc-100">
            <div className="p-3 rounded-2xl bg-zinc-100 text-[#202023]">
              <Key className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-extrabold text-[#202023]">NVIDIA NIM & LLM Configuration</h2>
              <p className="text-xs text-zinc-500 font-medium">Autonomous reasoning credentials for Sage & Scout agents</p>
            </div>
          </div>

          <div className="space-y-4 pt-2">
            <div>
              <label className="block text-xs font-bold text-zinc-700 mb-1.5">
                NVIDIA NIM API Key
              </label>
              <input
                type="password"
                value={nvidiaApiKey}
                onChange={(e) => setNvidiaApiKey(e.target.value)}
                className="w-full px-4 py-2.5 text-xs bg-[#f8f9fb] border border-[#E2E4EA] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#202023] font-mono"
                placeholder="nvapi-..."
              />
              <p className="text-[11px] text-zinc-400 mt-1 font-medium">
                Used for high-throughput lifecycle reasoning and alternative compatibility synthesis.
              </p>
            </div>

            <div>
              <label className="block text-xs font-bold text-zinc-700 mb-1.5">
                Primary Inference Model
              </label>
              <select
                value={modelName}
                onChange={(e) => setModelName(e.target.value)}
                className="w-full px-4 py-2.5 text-xs bg-[#f8f9fb] border border-[#E2E4EA] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#202023] font-medium"
              >
                <option value="meta/llama-3.3-70b-instruct">meta/llama-3.3-70b-instruct (Production)</option>
                <option value="mistralai/mixtral-8x22b-instruct-v0.1">mistralai/mixtral-8x22b-instruct-v0.1</option>
                <option value="nvidia/llama-3.1-nemotron-70b-instruct">nvidia/llama-3.1-nemotron-70b-instruct</option>
              </select>
            </div>
          </div>
        </div>

        {/* Card 2: Deterministic Lifecycle Rules */}
        <div className="bg-white rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] p-6 space-y-4">
          <div className="flex items-center gap-3 pb-4 border-b border-zinc-100">
            <div className="p-3 rounded-2xl bg-zinc-100 text-[#202023]">
              <Sliders className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-extrabold text-[#202023]">Lifecycle Urgency Thresholds</h2>
              <p className="text-xs text-zinc-500 font-medium">Days remaining before OEM support sunset triggers alert escalations</p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-2">
            <div>
              <label className="block text-xs font-bold text-red-600 mb-1.5">
                Critical Threshold (Days)
              </label>
              <input
                type="number"
                value={criticalDays}
                onChange={(e) => setCriticalDays(Number(e.target.value))}
                className="w-full px-4 py-2.5 text-xs bg-red-50/40 border border-red-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-red-500 font-bold text-red-600"
              />
              <p className="text-[10px] text-zinc-400 mt-1">Default: &le; 30 days</p>
            </div>

            <div>
              <label className="block text-xs font-bold text-amber-600 mb-1.5">
                High Urgency (Days)
              </label>
              <input
                type="number"
                value={highDays}
                onChange={(e) => setHighDays(Number(e.target.value))}
                className="w-full px-4 py-2.5 text-xs bg-amber-50/40 border border-amber-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-amber-500 font-bold text-amber-600"
              />
              <p className="text-[10px] text-zinc-400 mt-1">Default: 31–90 days</p>
            </div>

            <div>
              <label className="block text-xs font-bold text-[#202023] mb-1.5">
                Medium Urgency (Days)
              </label>
              <input
                type="number"
                value={mediumDays}
                onChange={(e) => setMediumDays(Number(e.target.value))}
                className="w-full px-4 py-2.5 text-xs bg-[#f8f9fb] border border-[#E2E4EA] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#202023] font-bold text-[#202023]"
              />
              <p className="text-[10px] text-zinc-400 mt-1">Default: 91–180 days</p>
            </div>
          </div>
        </div>

        {/* Save Controls */}
        <div className="flex items-center justify-between pt-2">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-[#D8FF3E] animate-pulse" />
            <span className="text-xs font-bold text-[#202023]">LangGraph Pipeline Connected</span>
          </div>

          <button
            type="submit"
            className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-sm transition-all cursor-pointer hover:scale-[1.02]"
          >
            {saved ? <Check className="w-4 h-4 text-[#D8FF3E]" /> : <Save className="w-4 h-4 text-[#D8FF3E]" />}
            {saved ? 'Settings Saved Successfully' : 'Save Changes'}
          </button>
        </div>
      </form>
    </div>
  );
};

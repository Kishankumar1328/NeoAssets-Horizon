import React from 'react';
import { FileBarChart, Download, FileSpreadsheet, FileText, ShieldAlert, Sparkles, CheckCircle2, ArrowRight } from 'lucide-react';

export const ReportsPage: React.FC = () => {
  const handleDownloadCsv = () => {
    window.open('http://127.0.0.1:8000/api/v1/equipment/export', '_blank');
  };

  return (
    <div className="space-y-6 max-w-[1520px] mx-auto pb-12">
      {/* 1. Header */}
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight text-[#202023]">
          Reports
        </h1>
        <p className="text-sm text-zinc-500 font-medium mt-0.5">
          Generate comprehensive audit compliance documents, lifecycle milestones, and risk reports
        </p>
      </div>

      {/* 2. 4 Report Cards (Section 24) */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {/* Card 1: Equipment Inventory Report */}
        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between space-y-4 hover:shadow-md transition-all">
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-3">
              <div className="p-3.5 rounded-2xl bg-zinc-100 text-[#202023]">
                <FileSpreadsheet className="w-6 h-6" />
              </div>
              <div>
                <h3 className="text-base font-extrabold text-[#202023]">Equipment Inventory Master Report</h3>
                <p className="text-xs text-zinc-500 font-medium mt-0.5">Full hardware register with serials, OEMs, and plant locations</p>
              </div>
            </div>
            <span className="px-3 py-1 rounded-full text-[10px] font-black bg-zinc-100 text-[#202023]">
              CSV / Excel
            </span>
          </div>

          <div className="pt-3 flex items-center justify-between border-t border-zinc-100">
            <span className="text-xs text-zinc-400 font-medium">Updated 5 minutes ago</span>
            <button
              onClick={handleDownloadCsv}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-xs transition-all cursor-pointer hover:scale-[1.02]"
            >
              <Download className="w-3.5 h-3.5 text-[#D8FF3E]" />
              Export CSV
            </button>
          </div>
        </div>

        {/* Card 2: Lifecycle Risk & Support Sunset Report */}
        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between space-y-4 hover:shadow-md transition-all">
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-3">
              <div className="p-3.5 rounded-2xl bg-red-50 text-red-600">
                <ShieldAlert className="w-6 h-6" />
              </div>
              <div>
                <h3 className="text-base font-extrabold text-[#202023]">Lifecycle Risk & Expiry Schedule</h3>
                <p className="text-xs text-zinc-500 font-medium mt-0.5">Critical & High risk hardware approaching End-of-Support thresholds</p>
              </div>
            </div>
            <span className="px-3 py-1 rounded-full text-[10px] font-black bg-red-50 text-red-700">
              Executive PDF
            </span>
          </div>

          <div className="pt-3 flex items-center justify-between border-t border-zinc-100">
            <span className="text-xs text-zinc-400 font-medium">Includes 2025–2028 projections</span>
            <button
              onClick={handleDownloadCsv}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-xs transition-all cursor-pointer hover:scale-[1.02]"
            >
              <Download className="w-3.5 h-3.5 text-[#D8FF3E]" />
              Export Risk Schedule
            </button>
          </div>
        </div>

        {/* Card 3: AI Research & Evidence Audit Report */}
        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between space-y-4 hover:shadow-md transition-all">
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-3">
              <div className="p-3.5 rounded-2xl bg-[#B8AEF5]/20 text-[#6754d6]">
                <Sparkles className="w-6 h-6" />
              </div>
              <div>
                <h3 className="text-base font-extrabold text-[#202023]">AI Evidence & Citations Audit</h3>
                <p className="text-xs text-zinc-500 font-medium mt-0.5">Verified OEM bulletin quotes, URLs, and confidence scores</p>
              </div>
            </div>
            <span className="px-3 py-1 rounded-full text-[10px] font-black bg-[#B8AEF5]/20 text-[#6754d6]">
              Audit Trail
            </span>
          </div>

          <div className="pt-3 flex items-center justify-between border-t border-zinc-100">
            <span className="text-xs text-zinc-400 font-medium">Sage Agent verified citations</span>
            <button
              onClick={handleDownloadCsv}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-xs transition-all cursor-pointer hover:scale-[1.02]"
            >
              <Download className="w-3.5 h-3.5 text-[#D8FF3E]" />
              Export Audit Trail
            </button>
          </div>
        </div>

        {/* Card 4: Migration & Swap Roadmap Report */}
        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between space-y-4 hover:shadow-md transition-all">
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-3">
              <div className="p-3.5 rounded-2xl bg-[#D8FF3E]/30 text-[#202023]">
                <CheckCircle2 className="w-6 h-6" />
              </div>
              <div>
                <h3 className="text-base font-extrabold text-[#202023]">Drop-in Compatibility Guide</h3>
                <p className="text-xs text-zinc-500 font-medium mt-0.5">Recommended successor hardware, pin compatibility, and technical notes</p>
              </div>
            </div>
            <span className="px-3 py-1 rounded-full text-[10px] font-black bg-[#D8FF3E]/30 text-[#202023]">
              Technical Guide
            </span>
          </div>

          <div className="pt-3 flex items-center justify-between border-t border-zinc-100">
            <span className="text-xs text-zinc-400 font-medium">Swap Agent compatibility index</span>
            <button
              onClick={handleDownloadCsv}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-xs transition-all cursor-pointer hover:scale-[1.02]"
            >
              <Download className="w-3.5 h-3.5 text-[#D8FF3E]" />
              Export Roadmap
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

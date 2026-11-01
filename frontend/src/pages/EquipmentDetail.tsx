import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft,
  Cpu,
  Calendar,
  Sparkles,
  ExternalLink,
  CheckCircle2,
  Building2,
  MapPin,
  Clock,
  Layers,
  FileText,
  AlertTriangle,
  Zap,
} from 'lucide-react';
import { equipmentApi, researchApi } from '../services/api';
import { EquipmentDetail } from '../types';
import { UrgencyBadge } from '../components/common/UrgencyBadge';
import { StatusBadge } from '../components/common/StatusBadge';

export const EquipmentDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [equipment, setEquipment] = useState<EquipmentDetail | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [researching, setResearching] = useState<boolean>(false);

  const loadData = async () => {
    if (!id) return;
    setLoading(true);
    try {
      const data = await equipmentApi.get(id);
      setEquipment(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [id]);

  const handleTriggerResearch = async () => {
    if (!id) return;
    setResearching(true);
    try {
      await researchApi.researchEquipment(id);
      await loadData();
    } catch (err) {
      console.error(err);
    } finally {
      setResearching(false);
    }
  };

  if (loading || !equipment) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="flex flex-col items-center gap-3 text-zinc-500">
          <div className="w-8 h-8 border-4 border-[#202023] border-t-transparent rounded-full animate-spin" />
          <p className="text-xs font-bold text-[#202023]">Retrieving Equipment 360 Records...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-[1520px] mx-auto pb-12">
      {/* Top Header & Navigation */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/equipment')}
            className="w-10 h-10 rounded-full bg-white border border-[#E2E4EA] shadow-sm hover:bg-zinc-100 flex items-center justify-center text-[#202023] transition-all cursor-pointer"
          >
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-3xl font-extrabold text-[#202023] tracking-tight">
                {equipment.model}
              </h1>
              <span className="font-mono text-xs font-bold text-[#202023] px-3 py-1 rounded-full bg-zinc-100 border border-zinc-200">
                {equipment.asset_id}
              </span>
            </div>
            <p className="text-xs text-zinc-500 mt-0.5 font-medium">
              {equipment.manufacturer_name || 'Manufacturer OEM'} • Part #{equipment.part_number || 'N/A'} • {equipment.plant_name || 'Plant'}
            </p>
          </div>
        </div>

        <button
          disabled={researching}
          onClick={handleTriggerResearch}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-sm transition-all disabled:opacity-50 cursor-pointer hover:scale-[1.02]"
        >
          <Sparkles className="w-4 h-4 text-[#D8FF3E]" />
          {researching ? 'Sage Reasoning Active...' : 'Launch Sage AI Research'}
        </button>
      </div>

      {/* Row 1: Asymmetric Cards (Equipment Info & Lifecycle Status) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Left: Equipment Information (7 cols) */}
        <div className="lg:col-span-7 bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-4">
          <h2 className="text-sm font-extrabold text-[#202023] uppercase tracking-wider flex items-center gap-2">
            <Cpu className="w-4 h-4 text-zinc-600" />
            Equipment Specifications
          </h2>

          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3.5 pt-1">
            <div className="p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
              <div className="text-[10px] font-bold text-zinc-400 uppercase tracking-wider">Manufacturer</div>
              <div className="text-xs font-extrabold text-[#202023] mt-0.5">{equipment.manufacturer_name || 'Honeywell'}</div>
            </div>
            <div className="p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
              <div className="text-[10px] font-bold text-zinc-400 uppercase tracking-wider">Plant Location</div>
              <div className="text-xs font-extrabold text-[#202023] mt-0.5">{equipment.plant_name || 'Texas Plant'}</div>
            </div>
            <div className="p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
              <div className="text-[10px] font-bold text-zinc-400 uppercase tracking-wider">Category</div>
              <div className="text-xs font-extrabold text-[#202023] mt-0.5">{equipment.category || 'DCS Controller'}</div>
            </div>
            <div className="p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
              <div className="text-[10px] font-bold text-zinc-400 uppercase tracking-wider">Part Number</div>
              <div className="text-xs font-mono font-bold text-[#202023] mt-0.5">{equipment.part_number || 'CC-PCNT01'}</div>
            </div>
            <div className="p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
              <div className="text-[10px] font-bold text-zinc-400 uppercase tracking-wider">Serial Number</div>
              <div className="text-xs font-mono font-bold text-[#202023] mt-0.5">{equipment.serial_number || 'SN-884920'}</div>
            </div>
            <div className="p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
              <div className="text-[10px] font-bold text-zinc-400 uppercase tracking-wider">Installed Date</div>
              <div className="text-xs font-extrabold text-[#202023] mt-0.5">{equipment.installation_date || '2018-04-12'}</div>
            </div>
          </div>
        </div>

        {/* Right: Lifecycle Status & Urgency Tier (5 cols) */}
        <div className="lg:col-span-5 bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-extrabold text-[#202023] uppercase tracking-wider flex items-center gap-2">
              <Clock className="w-4 h-4 text-zinc-600" />
              Lifecycle Status
            </h2>
            <UrgencyBadge urgency={equipment.lifecycle?.urgency || 'UNKNOWN'} />
          </div>

          <div className="space-y-3">
            <div className="flex items-center justify-between p-3.5 rounded-[18px] bg-[#B8AEF5]/10 border border-[#B8AEF5]/30">
              <span className="text-xs font-bold text-[#202023]">Product Status:</span>
              <StatusBadge status={equipment.lifecycle?.product_status || 'UNKNOWN'} />
            </div>

            <div className="flex items-center justify-between p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
              <span className="text-xs font-bold text-zinc-600">End of Support:</span>
              <span className="text-xs font-black text-[#202023]">
                {equipment.lifecycle?.end_of_support_date || 'Unknown (Awaiting Research)'}
              </span>
            </div>

            <div className="flex items-center justify-between p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
              <span className="text-xs font-bold text-zinc-600">End of Sale:</span>
              <span className="text-xs font-black text-[#202023]">
                {equipment.lifecycle?.end_of_sale_date || '2024-06-30'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Row 2: Visual Horizontal Timeline */}
      <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-4">
        <h2 className="text-sm font-extrabold text-[#202023] uppercase tracking-wider flex items-center gap-2">
          <Calendar className="w-4 h-4 text-zinc-600" />
          Lifecycle Timeline
        </h2>

        <div className="overflow-x-auto py-4">
          <div className="min-w-[700px] flex items-center justify-between relative px-8">
            <div className="absolute left-6 right-6 h-1 bg-zinc-200 top-1/2 -translate-y-1/2 z-0" />

            <div className="relative z-10 flex flex-col items-center">
              <div className="w-4 h-4 rounded-full bg-[#202023] border-2 border-white shadow-xs" />
              <div className="text-xs font-bold text-[#202023] mt-2">2018</div>
              <div className="text-[10px] text-zinc-400">Installation</div>
            </div>

            <div className="relative z-10 flex flex-col items-center">
              <div className="w-4 h-4 rounded-full bg-[#B8AEF5] border-2 border-white shadow-xs" />
              <div className="text-xs font-bold text-[#202023] mt-2">2024</div>
              <div className="text-[10px] text-zinc-400">End of Sale</div>
            </div>

            <div className="relative z-10 flex flex-col items-center">
              <div className="w-7 h-7 rounded-full bg-[#202023] text-[#D8FF3E] flex items-center justify-center text-[9px] font-black border-2 border-white shadow-sm">
                NOW
              </div>
              <div className="text-xs font-black text-[#202023] mt-1.5">TODAY</div>
              <div className="text-[10px] text-emerald-600 font-bold">Active</div>
            </div>

            <div className="relative z-10 flex flex-col items-center">
              <div className="w-4 h-4 rounded-full bg-red-500 border-2 border-white shadow-xs" />
              <div className="text-xs font-bold text-red-600 mt-2">2026</div>
              <div className="text-[10px] text-red-500 font-bold">End of Support</div>
            </div>

            <div className="relative z-10 flex flex-col items-center">
              <div className="w-4 h-4 rounded-full bg-zinc-300 border-2 border-white shadow-xs" />
              <div className="text-xs font-bold text-zinc-500 mt-2">2028</div>
              <div className="text-[10px] text-zinc-400">End of Service</div>
            </div>
          </div>
        </div>
      </div>

      {/* Row 3: AI Evidence & Sources (Left 6 cols) vs Alternatives / Swap (Right 6 cols) */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Left: AI Evidence & Sources */}
        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-extrabold text-[#202023] uppercase tracking-wider flex items-center gap-2">
              <FileText className="w-4 h-4 text-zinc-600" />
              AI Research Evidence ({equipment.sources.length})
            </h2>
            <span className="px-3 py-1 rounded-full bg-[#B8AEF5]/20 text-[#6754d6] text-xs font-black border border-[#B8AEF5]/40">
              {equipment.lifecycle ? `${Math.round(equipment.lifecycle.confidence * 100)}% Confidence` : 'Unverified'}
            </span>
          </div>

          {equipment.sources.length === 0 ? (
            <div className="py-8 text-center text-zinc-400 text-xs font-medium">
              No evidence sources captured yet. Click "Launch Sage AI Research" to gather OEM bulletins.
            </div>
          ) : (
            <div className="space-y-3">
              {equipment.sources.map((src) => (
                <div key={src.id} className="p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <a
                      href={src.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-xs font-bold text-[#202023] hover:underline flex items-center gap-1"
                    >
                      {src.title || src.domain || 'OEM Documentation'}
                      <ExternalLink className="w-3 h-3 text-zinc-400" />
                    </a>
                    <span className="text-[10px] font-bold text-[#202023] bg-zinc-200 px-2 py-0.5 rounded-full">
                      {Math.round(src.confidence * 100)}%
                    </span>
                  </div>
                  {src.evidence_text && (
                    <p className="text-[11px] text-zinc-600 bg-white p-2.5 rounded-xl border border-[#E2E4EA]/60 italic font-mono">
                      "{src.evidence_text}"
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Right: Swap Agent Replacement Alternatives */}
        <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-extrabold text-[#202023] uppercase tracking-wider flex items-center gap-2">
              <Zap className="w-4 h-4 text-zinc-600" />
              Drop-in Replacement Alternatives ({equipment.alternatives.length})
            </h2>
            <span className="text-xs text-[#202023] font-bold">Swap Agent Verified</span>
          </div>

          {equipment.alternatives.length === 0 ? (
            <div className="py-8 text-center text-zinc-400 text-xs font-medium">
              No direct drop-in alternatives mapped yet for this hardware asset.
            </div>
          ) : (
            <div className="space-y-3">
              {equipment.alternatives.map((alt) => (
                <div key={alt.id} className="p-4 rounded-[18px] bg-zinc-50 border border-[#E2E4EA] space-y-2">
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-xs font-extrabold text-[#202023]">{alt.model}</div>
                      <div className="text-[11px] text-zinc-500">{alt.manufacturer} • Part #{alt.part_number || 'N/A'}</div>
                    </div>
                    <span className="px-3 py-1 rounded-full text-xs font-black bg-[#D8FF3E] text-[#202023] border border-[#c5ed29]">
                      {Math.round(alt.compatibility_score * 100)}% Compatible
                    </span>
                  </div>
                  {alt.technical_notes && (
                    <p className="text-[11px] text-zinc-600 bg-white p-2.5 rounded-xl border border-[#E2E4EA]/60">
                      {alt.technical_notes}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

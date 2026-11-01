import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  Cpu,
  Search,
  Download,
  Plus,
  Sparkles,
  Filter,
  ArrowRight,
  ShieldAlert,
  SlidersHorizontal,
} from 'lucide-react';
import { equipmentApi, researchApi } from '../services/api';
import { Equipment } from '../types';
import { UrgencyBadge } from '../components/common/UrgencyBadge';
import { StatusBadge } from '../components/common/StatusBadge';

export const EquipmentPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  const [equipmentList, setEquipmentList] = useState<Equipment[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [search, setSearch] = useState<string>(searchParams.get('search') || '');
  const [urgencyFilter, setUrgencyFilter] = useState<string>(searchParams.get('urgency') || 'ALL');
  const [researchingId, setResearchingId] = useState<string | null>(null);

  const loadEquipment = async () => {
    setLoading(true);
    try {
      const data = await equipmentApi.list({
        search: search || undefined,
        urgency: urgencyFilter !== 'ALL' ? urgencyFilter : undefined,
      });
      setEquipmentList(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEquipment();
  }, [search, urgencyFilter]);

  const handleResearch = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setResearchingId(id);
    try {
      await researchApi.researchEquipment(id);
      await loadEquipment();
    } catch (err) {
      console.error(err);
    } finally {
      setResearchingId(null);
    }
  };

  const handleExportCsv = () => {
    window.open('http://127.0.0.1:8000/api/v1/equipment/export', '_blank');
  };

  return (
    <div className="space-y-6 max-w-[1520px] mx-auto pb-12">
      {/* 1. Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-[#202023]">
            Equipment
          </h1>
          <p className="text-sm text-zinc-500 font-medium mt-0.5">
            All equipment assets across your industrial facilities
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={handleExportCsv}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-full bg-white hover:bg-zinc-100 text-[#202023] text-xs font-bold border border-[#E2E4EA] shadow-sm transition-all cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-zinc-600" />
            Export CSV
          </button>
          <button
            onClick={() => navigate('/import')}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-sm transition-all cursor-pointer hover:scale-[1.02]"
          >
            <Plus className="w-4 h-4 text-[#D8FF3E]" />
            Add Equipment
          </button>
        </div>
      </div>

      {/* 2. Filter & Search Bar */}
      <div className="bg-white p-4 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="w-4 h-4 absolute left-4 top-1/2 -translate-y-1/2 text-zinc-400" />
          <input
            type="text"
            placeholder="Search equipment, model, OEM, part number..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 text-xs bg-[#f8f9fb] border border-[#E2E4EA] rounded-full focus:outline-none focus:ring-2 focus:ring-[#202023] font-medium"
          />
        </div>

        {/* Urgency Filter Pills */}
        <div className="flex items-center gap-1.5 overflow-x-auto">
          <span className="text-xs font-bold text-zinc-500 mr-1.5">Risk Tier:</span>
          {['ALL', 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].map((lvl) => (
            <button
              key={lvl}
              onClick={() => setUrgencyFilter(lvl)}
              className={`px-3.5 py-1.5 rounded-full text-xs font-bold transition-all cursor-pointer whitespace-nowrap ${
                urgencyFilter === lvl
                  ? 'bg-[#202023] text-white shadow-sm'
                  : 'bg-zinc-100 text-zinc-600 hover:bg-zinc-200 border border-transparent'
              }`}
            >
              {lvl}
            </button>
          ))}
        </div>
      </div>

      {/* 3. Modern Enterprise Table */}
      <div className="bg-white rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#f8f9fb] text-[#202023] font-extrabold border-b border-[#E2E4EA]/80 uppercase tracking-wider text-[11px]">
              <tr>
                <th className="py-4 px-5">Asset</th>
                <th className="py-4 px-5">Equipment / Model</th>
                <th className="py-4 px-5">Manufacturer</th>
                <th className="py-4 px-5">Plant</th>
                <th className="py-4 px-5">Lifecycle</th>
                <th className="py-4 px-5">Risk</th>
                <th className="py-4 px-5">Support Deadline</th>
                <th className="py-4 px-5 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-100 font-medium">
              {loading ? (
                <tr>
                  <td colSpan={8} className="py-16 text-center text-zinc-500">
                    <div className="inline-block w-6 h-6 border-3 border-[#202023] border-t-transparent rounded-full animate-spin mb-2" />
                    <div className="text-xs font-semibold">Loading equipment records...</div>
                  </td>
                </tr>
              ) : equipmentList.length === 0 ? (
                <tr>
                  <td colSpan={8} className="py-16 text-center text-zinc-400">
                    No equipment records found matching the active filters.
                  </td>
                </tr>
              ) : (
                equipmentList.map((item) => (
                  <tr
                    key={item.id}
                    className="hover:bg-[#B8AEF5]/10 transition-colors group cursor-pointer"
                    onClick={() => navigate(`/equipment/${item.id}`)}
                  >
                    <td className="py-4 px-5 font-mono font-bold text-[#202023]">
                      <span className="bg-zinc-100 group-hover:bg-white px-2 py-1 rounded-md transition-colors">
                        {item.asset_id}
                      </span>
                    </td>
                    <td className="py-4 px-5">
                      <div className="font-bold text-[#202023] group-hover:text-black transition-colors">
                        {item.model}
                      </div>
                      <div className="text-[11px] text-zinc-400 mt-0.5">
                        {item.category || item.part_number || 'Industrial Unit'}
                      </div>
                    </td>
                    <td className="py-4 px-5 font-semibold text-zinc-700">
                      {item.manufacturer_name || 'Unknown OEM'}
                    </td>
                    <td className="py-4 px-5 text-zinc-600">
                      {item.plant_name || 'Texas Plant'}
                    </td>
                    <td className="py-4 px-5">
                      <StatusBadge status={item.lifecycle?.product_status || 'UNKNOWN'} />
                    </td>
                    <td className="py-4 px-5">
                      <UrgencyBadge urgency={item.lifecycle?.urgency || 'UNKNOWN'} />
                    </td>
                    <td className="py-4 px-5 font-bold text-zinc-700">
                      {item.lifecycle?.end_of_support_date || item.lifecycle?.end_of_sale_date || '2027'}
                    </td>
                    <td className="py-4 px-5 text-right space-x-2" onClick={(e) => e.stopPropagation()}>
                      <button
                        onClick={() => navigate(`/equipment/${item.id}`)}
                        className="px-3.5 py-1.5 text-xs font-bold text-[#202023] hover:bg-zinc-100 border border-zinc-200 rounded-full transition-colors cursor-pointer"
                      >
                        Inspect →
                      </button>
                      <button
                        disabled={researchingId === item.id}
                        onClick={(e) => handleResearch(item.id, e)}
                        className="px-3.5 py-1.5 text-xs font-bold text-[#202023] bg-[#D8FF3E] hover:bg-[#cbf42e] rounded-full transition-colors disabled:opacity-50 cursor-pointer shadow-xs"
                      >
                        {researchingId === item.id ? 'Researching...' : 'AI Research'}
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

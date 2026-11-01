import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, MapPin, ChevronRight, X } from 'lucide-react';
import { plantsApi } from '../services/api';
import { Plant } from '../types';

export const Plants: React.FC = () => {
  const navigate = useNavigate();
  const [plants, setPlants] = useState<Plant[]>([]);
  const [showModal, setShowModal] = useState<boolean>(false);

  // Form State
  const [name, setName] = useState('');
  const [code, setCode] = useState('');
  const [location, setLocation] = useState('');
  const [country, setCountry] = useState('USA');
  const [industry, setIndustry] = useState('Petrochemical');
  const [description, setDescription] = useState('');

  const loadPlants = async () => {
    try {
      const data = await plantsApi.list();
      setPlants(data);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadPlants();
  }, []);

  const handleCreatePlant = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name || !code) return;

    try {
      await plantsApi.create({
        name,
        code,
        location,
        country,
        industry,
        description,
      });
      setShowModal(false);
      setName('');
      setCode('');
      setLocation('');
      setDescription('');
      await loadPlants();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6 max-w-[1520px] mx-auto pb-12">
      {/* 1. Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-[#202023]">
            Plants
          </h1>
          <p className="text-sm text-zinc-500 font-medium mt-0.5">
            Manage your industrial facilities and operational sites
          </p>
        </div>

        <button
          onClick={() => setShowModal(true)}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-sm transition-all cursor-pointer hover:scale-[1.02] active:scale-[0.98]"
        >
          <Plus className="w-4 h-4 text-[#D8FF3E]" />
          + Add Plant
        </button>
      </div>

      {/* 2. Plant Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {plants.map((plant) => {
          const coverage = plant.research_coverage || 0;
          const critical = plant.critical_risks || 0;
          const high = plant.high_risks || 0;
          const equipCount = plant.equipment_count || 0;
          const riskLabel =
            critical > 0 ? 'CRITICAL RISK' : high > 0 ? 'HIGH RISK' : 'MONITORED';
          const riskColor =
            critical > 0
              ? 'bg-red-100 text-red-700'
              : high > 0
              ? 'bg-amber-100 text-amber-700'
              : 'bg-[#D8FF3E]/30 text-[#3a3a00]';

          return (
            <div
              key={plant.id}
              onClick={() => navigate(`/equipment?plant=${plant.id}`)}
              className="bg-white rounded-[24px] border border-[#E2E4EA]/60 p-6 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.04)] hover:shadow-[0_16px_40px_-8px_rgba(0,0,0,0.10)] hover:border-zinc-300 transition-all cursor-pointer group flex flex-col gap-5"
            >
              {/* ── Top: Badge row ── */}
              <div className="flex items-center justify-between">
                {/* Plant code pill — matches reference "coming soon" pill */}
                <span className="px-3.5 py-1.5 rounded-full bg-zinc-100 border border-zinc-200 text-[11px] font-black text-zinc-600 tracking-widest uppercase font-mono group-hover:bg-[#202023] group-hover:text-[#D8FF3E] group-hover:border-[#202023] transition-all">
                  {plant.code}
                </span>
                <span className={`px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-wider ${riskColor}`}>
                  {riskLabel}
                </span>
              </div>

              {/* ── Hero Title (large bold — matches reference card title) ── */}
              <div>
                <h3 className="text-2xl font-black text-[#202023] leading-tight tracking-tight group-hover:text-black transition-colors">
                  {plant.name}
                </h3>
                <div className="flex items-center gap-1.5 mt-2 text-xs text-zinc-500 font-medium">
                  <MapPin className="w-3.5 h-3.5 text-zinc-400 shrink-0" />
                  <span>{plant.location || plant.country || 'Location not set'}</span>
                  {plant.industry && (
                    <>
                      <span className="text-zinc-300">•</span>
                      <span className="text-zinc-400">{plant.industry}</span>
                    </>
                  )}
                </div>
              </div>

              {/* ── Stats Row (matches reference data row) ── */}
              <div className="grid grid-cols-3 gap-2">
                <div className="flex flex-col items-center justify-center p-3 rounded-[14px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
                  <span className="text-[10px] font-extrabold text-zinc-400 uppercase tracking-wider">Equipment</span>
                  <span className="text-xl font-black text-[#202023] mt-0.5">{equipCount}</span>
                </div>
                <div className="flex flex-col items-center justify-center p-3 rounded-[14px] bg-red-50/60 border border-red-100/60">
                  <span className="text-[10px] font-extrabold text-red-400 uppercase tracking-wider">Critical</span>
                  <span className="text-xl font-black text-red-600 mt-0.5">{critical}</span>
                </div>
                <div className="flex flex-col items-center justify-center p-3 rounded-[14px] bg-amber-50/60 border border-amber-100/60">
                  <span className="text-[10px] font-extrabold text-amber-500 uppercase tracking-wider">High</span>
                  <span className="text-xl font-black text-amber-600 mt-0.5">{high}</span>
                </div>
              </div>

              {/* ── Research Coverage Bar (matches reference slider/progress element) ── */}
              <div>
                <div className="flex items-center justify-between text-xs font-bold mb-2">
                  <span className="text-zinc-500">Research Coverage</span>
                  <span className="text-[#202023] font-black">{coverage}%</span>
                </div>
                {/* Track */}
                <div className="relative h-2 w-full bg-zinc-100 rounded-full overflow-hidden">
                  <div
                    className="absolute left-0 top-0 h-full bg-[#B8AEF5] rounded-full transition-all duration-500"
                    style={{ width: `${coverage}%` }}
                  />
                </div>
                {/* Low / Medium / High labels — matches reference card label row */}
                <div className="flex justify-between mt-1.5 text-[10px] font-bold text-zinc-300">
                  <span>0%</span>
                  <span>50%</span>
                  <span>100%</span>
                </div>
              </div>

              {/* ── Footer ── */}
              <div className="pt-4 border-t border-zinc-100 flex items-center justify-between">
                <span className="text-xs text-zinc-400 font-medium">View equipment →</span>
                <ChevronRight className="w-4 h-4 text-zinc-300 group-hover:text-[#202023] group-hover:translate-x-1 transition-all" />
              </div>
            </div>
          );
        })}
      </div>


      {/* Modal: Add Plant */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-[#202023]/60 backdrop-blur-xs p-4">
          <div className="bg-white rounded-[28px] border border-[#E2E4EA] shadow-2xl w-full max-w-lg p-7 animate-in fade-in zoom-in duration-200">
            <div className="flex items-center justify-between pb-4 border-b border-zinc-100">
              <h3 className="text-lg font-black text-[#202023]">Add Industrial Plant</h3>
              <button
                onClick={() => setShowModal(false)}
                className="w-8 h-8 rounded-full bg-zinc-100 hover:bg-zinc-200 flex items-center justify-center text-zinc-500 hover:text-[#202023] cursor-pointer transition-colors"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleCreatePlant} className="space-y-4 mt-5">
              <div>
                <label className="block text-xs font-bold text-zinc-700 mb-1">Facility Name *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Texas Gulf Coast Refining Unit"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full px-4 py-2.5 text-xs bg-[#f8f9fb] border border-[#E2E4EA] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#202023] font-medium"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-bold text-zinc-700 mb-1">Plant Code *</label>
                  <input
                    type="text"
                    required
                    placeholder="PLANT-TX-01"
                    value={code}
                    onChange={(e) => setCode(e.target.value)}
                    className="w-full px-4 py-2.5 text-xs bg-[#f8f9fb] border border-[#E2E4EA] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#202023] font-mono uppercase font-bold"
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold text-zinc-700 mb-1">Industry Sector</label>
                  <select
                    value={industry}
                    onChange={(e) => setIndustry(e.target.value)}
                    className="w-full px-4 py-2.5 text-xs bg-[#f8f9fb] border border-[#E2E4EA] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#202023] font-medium"
                  >
                    <option value="Petrochemical">Petrochemical</option>
                    <option value="Oil & Gas">Oil & Gas</option>
                    <option value="Power Generation">Power Generation</option>
                    <option value="Chemicals">Chemicals</option>
                    <option value="Water Treatment">Water Treatment</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold text-zinc-700 mb-1">Location / Country</label>
                <input
                  type="text"
                  placeholder="Houston, TX, United States"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  className="w-full px-4 py-2.5 text-xs bg-[#f8f9fb] border border-[#E2E4EA] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#202023] font-medium"
                />
              </div>

              <div className="pt-4 flex items-center justify-end gap-2 border-t border-zinc-100">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-5 py-2.5 rounded-full text-xs font-bold text-zinc-600 hover:bg-zinc-100 cursor-pointer transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-6 py-2.5 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-extrabold shadow-sm cursor-pointer transition-all hover:scale-[1.02]"
                >
                  Register Plant
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

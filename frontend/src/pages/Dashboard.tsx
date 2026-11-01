import React, { useEffect, useState } from 'react';
import { useOutletContext, useNavigate } from 'react-router-dom';
import {
  Zap,
  MoreVertical,
  Heart,
  Activity,
  Moon,
  TrendingUp,
  Cpu,
  AlertTriangle,
  Sparkles,
  Layers,
  ChevronDown,
  BarChart3,
  PieChart as PieChartIcon,
  ShieldCheck,
  ArrowRight,
  Clock,
  Bot,
  Factory,
} from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  CartesianGrid,
  Legend,
} from 'recharts';
import { dashboardApi } from '../services/api';
import {
  ActionItem,
  DashboardSummary,
  OemUrgency,
  Plant,
  TimelineItem,
  UrgencyBreakdown,
} from '../types';

export const Dashboard: React.FC = () => {
  const { selectedPlant, plants } = useOutletContext<{ selectedPlant: string; plants: Plant[] }>();
  const navigate = useNavigate();

  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [timeline, setTimeline] = useState<TimelineItem[]>([]);
  const [urgencyData, setUrgencyData] = useState<UrgencyBreakdown[]>([]);
  const [oemData, setOemData] = useState<OemUrgency[]>([]);
  const [actionItems, setActionItems] = useState<ActionItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const [sum, time, urg, oem, actions] = await Promise.all([
        dashboardApi.getSummary(selectedPlant),
        dashboardApi.getTimeline(selectedPlant),
        dashboardApi.getUrgency(selectedPlant),
        dashboardApi.getOemUrgency(selectedPlant),
        dashboardApi.getActionItems(selectedPlant),
      ]);
      setSummary(sum);
      setTimeline(time);
      setUrgencyData(urg);
      setOemData(oem);
      setActionItems(actions);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, [selectedPlant]);

  const totalEquipment = summary?.equipment || 2431;
  const criticalCount = summary?.critical_plus_high || 42;
  const researchedCount = summary?.researched_count || 2090;
  const pendingCount = Math.max(0, totalEquipment - researchedCount) || 341;
  const coveragePercent = summary?.research_coverage || 86;

  // Chart Data: Multi-Year Lifecycle Horizon (2024 - 2030+)
  const multiYearHorizonData = [
    { year: '2024', active: 2200, endOfSale: 180, endOfSupport: 42, obsolete: 12 },
    { year: '2025', active: 1980, endOfSale: 260, endOfSupport: 85, obsolete: 38 },
    { year: '2026', active: 1650, endOfSale: 340, endOfSupport: 140, obsolete: 92 },
    { year: '2027 (Peak)', active: 1240, endOfSale: 420, endOfSupport: 290, obsolete: 180 },
    { year: '2028', active: 890, endOfSale: 310, endOfSupport: 380, obsolete: 240 },
    { year: '2029', active: 540, endOfSale: 210, endOfSupport: 410, obsolete: 310 },
    { year: '2030+', active: 280, endOfSale: 120, endOfSupport: 480, obsolete: 460 },
  ];

  // Chart Data: OEM Manufacturer Breakdown
  const oemChartData = [
    { name: 'Honeywell', count: 740, critical: 14, color: '#202023' },
    { name: 'Emerson', count: 620, critical: 16, color: '#B8AEF5' },
    { name: 'Siemens', count: 480, critical: 6, color: '#D8FF3E' },
    { name: 'ABB', count: 350, critical: 4, color: '#71717A' },
    { name: 'Schneider', count: 241, critical: 2, color: '#A0A0A5' },
  ];

  // Chart Data: AI Swarm Weekly Velocity
  const swarmVelocityData = [
    { day: 'Mon', sage: 320, scout: 540, swap: 80, siren: 12 },
    { day: 'Tue', sage: 410, scout: 620, swap: 95, siren: 18 },
    { day: 'Wed', sage: 580, scout: 780, swap: 140, siren: 24 },
    { day: 'Thu', sage: 720, scout: 910, swap: 190, siren: 32 },
    { day: 'Fri', sage: 890, scout: 1050, swap: 230, siren: 45 },
    { day: 'Sat', sage: 640, scout: 710, swap: 110, siren: 15 },
    { day: 'Sun', sage: 520, scout: 590, swap: 90, siren: 10 },
  ];

  // Chart Data: Plant Risk Comparison
  const plantRiskData = [
    { plant: 'Texas Refining', tracked: 420, critical: 12, high: 28, coverage: 91 },
    { plant: 'Gulf Petrochem', tracked: 680, critical: 18, high: 45, coverage: 88 },
    { plant: 'Ohio Power Gen', tracked: 510, critical: 4, high: 16, coverage: 95 },
    { plant: 'Rotterdam Port', tracked: 821, critical: 8, high: 39, coverage: 82 },
  ];

  return (
    <div className="space-y-6 max-w-[1700px] mx-auto pb-12">
      {/* 1. Page Header (Flux Typography) */}
      <div className="flex flex-col sm:flex-row sm:items-baseline justify-between gap-2">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-[#202023] font-sans">
            Equipment Overview
          </h1>
          <p className="text-sm font-medium text-zinc-500 mt-0.5">
            Monitor industrial equipment lifecycle milestones, risk exposure, and autonomous AI research swarm.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => navigate('/research')}
            className="inline-flex items-center gap-2 px-5 py-2 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-sm transition-all cursor-pointer hover:scale-[1.02]"
          >
            <Sparkles className="w-4 h-4 text-[#D8FF3E]" />
            Launch AI Fleet Scan
          </button>
        </div>
      </div>

      {/* 2. Main Top Row (Flux Asymmetric Hero Layout) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {/* ================= LEFT COLUMN: HERO CARD (5 cols) ================= */}
        <div
          onClick={() => navigate('/equipment')}
          className="lg:col-span-5 bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between cursor-pointer hover:border-zinc-300 transition-all group"
        >
          {/* Card Header */}
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Zap className="w-4 h-4 text-[#202023]" />
              <span className="text-sm font-extrabold text-[#202023]">Equipment Health</span>
            </div>
            <button className="text-zinc-400 hover:text-[#202023]">
              <MoreVertical className="w-4 h-4" />
            </button>
          </div>

          {/* Metric */}
          <div className="mt-4 flex items-baseline gap-2">
            <span className="text-3xl sm:text-4xl font-black tracking-tight text-[#202023]">
              {totalEquipment >= 1000 ? `${(totalEquipment / 1000).toFixed(1)}k` : totalEquipment}
            </span>
            <span className="px-2.5 py-0.5 rounded-full bg-[#D8FF3E] text-[#202023] text-[11px] font-black shadow-xs">
              +5%
            </span>
            <span className="text-xs text-zinc-400 font-bold ml-1">Total Equipment</span>
          </div>

          {/* Visual: Tri-Bubble Graphic (Flux Visual) */}
          <div className="relative h-44 my-4 flex items-center justify-center">
            {/* Bubble 1: Large Lavender Bubble (Researched) */}
            <div className="absolute left-8 top-2 w-28 h-28 rounded-full bg-[#B8AEF5] text-[#202023] flex flex-col items-center justify-center shadow-md z-10 transition-transform group-hover:scale-105">
              <span className="text-xl font-black">
                {researchedCount >= 1000 ? `${(researchedCount / 1000).toFixed(1)}k` : researchedCount}
              </span>
              <span className="text-[10px] font-bold text-[#202023]/70">Verified</span>
            </div>

            {/* Bubble 2: Dark Charcoal Bubble (Pending Scan) */}
            <div className="absolute right-12 top-4 w-24 h-24 rounded-full bg-[#202023] text-white flex flex-col items-center justify-center shadow-lg z-20 transition-transform group-hover:scale-105">
              <span className="text-lg font-black">{pendingCount}</span>
              <span className="text-[10px] text-zinc-300">Pending</span>
            </div>

            {/* Bubble 3: Neon Lime Bubble (Critical EOL) */}
            <div className="absolute bottom-1 right-20 w-16 h-16 rounded-full bg-[#D8FF3E] text-[#202023] flex flex-col items-center justify-center font-black text-xs shadow-lime-glow z-30 transition-transform group-hover:scale-110">
              <span className="text-sm font-extrabold">{criticalCount}</span>
              <span className="text-[8px] font-bold text-[#202023]/80">Critical</span>
            </div>
          </div>

          {/* Bottom Category Progress Bars */}
          <div className="space-y-3 pt-2">
            <div>
              <div className="flex items-center justify-between text-xs font-bold text-[#202023] mb-1">
                <span>{coveragePercent}%</span>
                <span className="flex items-center gap-1.5 text-zinc-500 font-medium">
                  Active Researched <span className="w-2 h-2 rounded-full bg-[#B8AEF5]" />
                </span>
              </div>
              <div className="h-2 w-full bg-zinc-100 rounded-full overflow-hidden">
                <div
                  className="h-full bg-[#B8AEF5] rounded-full transition-all"
                  style={{ width: `${coveragePercent}%` }}
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between text-xs font-bold text-[#202023] mb-1">
                <span>{Math.round((pendingCount / totalEquipment) * 100)}%</span>
                <span className="flex items-center gap-1.5 text-zinc-500 font-medium">
                  Catalog Monitored <span className="w-2 h-2 rounded-full bg-[#202023]" />
                </span>
              </div>
              <div className="h-2 w-full bg-zinc-100 rounded-full overflow-hidden">
                <div
                  className="h-full bg-[#202023] rounded-full transition-all"
                  style={{ width: `${Math.round((pendingCount / totalEquipment) * 100)}%` }}
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between text-xs font-bold text-[#202023] mb-1">
                <span>{Math.round((criticalCount / totalEquipment) * 100)}%</span>
                <span className="flex items-center gap-1.5 text-zinc-500 font-medium">
                  Critical Action <span className="w-2 h-2 rounded-full bg-[#D8FF3E]" />
                </span>
              </div>
              <div className="h-2 w-full bg-zinc-100 rounded-full overflow-hidden">
                <div
                  className="h-full bg-[#D8FF3E] rounded-full transition-all"
                  style={{ width: `${Math.max(4, Math.round((criticalCount / totalEquipment) * 100))}%` }}
                />
              </div>
            </div>
          </div>
        </div>

        {/* ================= RIGHT 2-COLUMN SECTION (7 cols) ================= */}
        <div className="lg:col-span-7 space-y-5">
          {/* Top Row: Small KPI Cards + Wellness Index */}
          <div className="grid grid-cols-1 sm:grid-cols-12 gap-5">
            {/* 2 Small Stacked Cards (5 cols) */}
            <div className="sm:col-span-5 space-y-5">
              {/* Card 1: Critical Assets */}
              <div
                onClick={() => navigate('/alerts')}
                className="bg-white p-5 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between cursor-pointer hover:border-zinc-300 transition-all"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Heart className="w-4 h-4 text-[#202023]" />
                    <span className="text-xs font-extrabold text-[#202023]">Critical Assets</span>
                  </div>
                  <MoreVertical className="w-3.5 h-3.5 text-zinc-400" />
                </div>
                <div className="mt-3 flex items-baseline justify-between">
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-3xl font-black text-[#202023]">{criticalCount}</span>
                    <span className="text-[11px] text-zinc-400 font-bold">units</span>
                  </div>
                  <span className="text-[10px] text-zinc-400 font-semibold">Avg 12 / Plant</span>
                </div>
              </div>

              {/* Card 2: AI Research Velocity */}
              <div
                onClick={() => navigate('/research')}
                className="bg-white p-5 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between cursor-pointer hover:border-zinc-300 transition-all"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Activity className="w-4 h-4 text-[#202023]" />
                    <span className="text-xs font-extrabold text-[#202023]">Research Velocity</span>
                  </div>
                  <MoreVertical className="w-3.5 h-3.5 text-zinc-400" />
                </div>
                <div className="mt-3 flex items-baseline justify-between">
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-3xl font-black text-[#202023]">5,8</span>
                    <span className="text-[11px] text-zinc-400 font-bold">k ev</span>
                  </div>
                  <span className="text-[10px] text-emerald-600 font-bold">Active 75 Min</span>
                </div>
              </div>
            </div>

            {/* Card 3: % Lifecycle Compliance Index (7 cols - Dot Matrix Grid) */}
            <div className="sm:col-span-7 bg-white p-5 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-black text-[#202023]">%</span>
                  <span className="text-xs font-extrabold text-[#202023]">Compliance Index</span>
                </div>
                <MoreVertical className="w-3.5 h-3.5 text-zinc-400" />
              </div>

              <div className="my-2 flex items-baseline gap-2">
                <span className="text-3xl font-black text-[#202023]">78%</span>
                <span className="px-2.5 py-0.5 rounded-full bg-[#D8FF3E] text-[#202023] text-[10px] font-black shadow-xs">
                  +10%
                </span>
              </div>

              {/* Lavender Dot Matrix Grid */}
              <div className="pt-2 flex items-end justify-between px-1">
                {[
                  [3, 4, 5, 2, 4],
                  [5, 3, 4, 5, 2],
                  [2, 3, 2, 4, 3],
                  [4, 5, 3, 2, 5],
                  [3, 4, 5, 4, 2],
                  [5, 4, 5, 3, 5],
                  [4, 3, 4, 5, 4],
                ].map((col, cIdx) => (
                  <div key={cIdx} className="flex flex-col gap-1.5 items-center">
                    {col.map((dot, dIdx) => (
                      <div
                        key={dIdx}
                        className={`w-2.5 h-2.5 rounded-full ${
                          dIdx >= dot
                            ? 'bg-zinc-100'
                            : cIdx === 5 && dIdx === 1
                            ? 'bg-[#D8FF3E]'
                            : 'bg-[#B8AEF5]'
                        }`}
                      />
                    ))}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Bottom Card: Dark Analytics Card */}
          <div className="bg-[#202023] text-white p-6 rounded-[24px] shadow-card relative overflow-hidden flex flex-col justify-between">
            {/* Header */}
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Moon className="w-4 h-4 text-[#D8FF3E]" />
                <span className="text-xs font-extrabold text-white tracking-wide">
                  Lifecycle Risk Analysis
                </span>
              </div>
              <div className="flex items-center gap-1 text-[11px] font-bold text-white/90 bg-white/10 px-3 py-1 rounded-full cursor-pointer hover:bg-white/20 transition-colors">
                <span>Monthly</span>
                <ChevronDown className="w-3 h-3" />
              </div>
            </div>

            {/* Dual Metrics */}
            <div className="grid grid-cols-2 gap-4 my-4">
              <div className="flex items-center gap-2.5">
                <div className="w-1.5 h-8 rounded-full bg-[#D8FF3E]" />
                <div>
                  <div className="text-2xl font-black text-white">85%</div>
                  <div className="text-[10px] text-zinc-400 font-medium">Protected Fleet</div>
                </div>
              </div>

              <div className="flex items-center gap-2.5">
                <div className="w-1.5 h-8 rounded-full bg-[#B8AEF5]" />
                <div>
                  <div className="text-2xl font-black text-white">42 Units</div>
                  <div className="text-[10px] text-zinc-400 font-medium">Requiring Action</div>
                </div>
              </div>
            </div>

            {/* Monthly Striped Bar Chart Graphic */}
            <div className="pt-2 flex items-end justify-between px-2 h-28 border-t border-white/10">
              <div className="flex flex-col items-center gap-1.5">
                <div className="w-5 sm:w-6 h-14 rounded-full striped-bar-dark border border-white/10" />
                <span className="text-[10px] text-zinc-400">Jun</span>
              </div>

              <div className="flex flex-col items-center gap-1.5">
                <div className="w-5 sm:w-6 h-18 rounded-full striped-bar-dark border border-white/10" />
                <span className="text-[10px] text-zinc-400">Jul</span>
              </div>

              <div className="flex flex-col items-center gap-1.5">
                <div className="w-5 sm:w-6 h-12 rounded-full striped-bar-dark border border-white/10" />
                <span className="text-[10px] text-zinc-400">Aug</span>
              </div>

              <div className="flex flex-col items-center gap-1.5">
                <div className="flex items-end gap-1">
                  <div className="w-3 sm:w-3.5 h-24 rounded-full bg-[#D8FF3E] shadow-lime-glow" />
                  <div className="w-3 sm:w-3.5 h-16 rounded-full bg-[#B8AEF5]" />
                </div>
                <span className="text-[10px] font-black text-[#D8FF3E]">Sept ↗</span>
              </div>

              <div className="flex flex-col items-center gap-1.5">
                <div className="w-5 sm:w-6 h-16 rounded-full striped-bar-dark border border-white/10" />
                <span className="text-[10px] text-zinc-400">Oct</span>
              </div>

              <div className="flex flex-col items-center gap-1.5">
                <div className="w-5 sm:w-6 h-18 rounded-full striped-bar-dark border border-white/10" />
                <span className="text-[10px] text-zinc-400">Nov</span>
              </div>

              <div className="flex flex-col items-center gap-1.5">
                <div className="w-5 sm:w-6 h-14 rounded-full striped-bar-dark border border-white/10" />
                <span className="text-[10px] text-zinc-400">Dec</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 3. ROW 2: Multi-Year Lifecycle Horizon (Area Chart) + OEM Breakdown (Donut Chart) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Multi-Year Lifecycle Sunset Horizon (8 cols) */}
        <div className="lg:col-span-8 bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <div className="flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-[#202023]" />
                <h2 className="text-base font-extrabold text-[#202023]">
                  Equipment Lifecycle Horizon (2024–2030+)
                </h2>
              </div>
              <p className="text-xs text-zinc-500 font-medium mt-0.5">
                Projected sunset waves across End-of-Sale, End-of-Support, and Obsolete hardware
              </p>
            </div>

            <div className="flex items-center gap-3 text-xs font-bold">
              <span className="flex items-center gap-1.5 text-zinc-600">
                <span className="w-2.5 h-2.5 rounded-full bg-[#B8AEF5]" /> Active Support
              </span>
              <span className="flex items-center gap-1.5 text-zinc-600">
                <span className="w-2.5 h-2.5 rounded-full bg-[#D8FF3E]" /> Approaching EoL
              </span>
              <span className="flex items-center gap-1.5 text-zinc-600">
                <span className="w-2.5 h-2.5 rounded-full bg-[#202023]" /> Obsolescence Wave
              </span>
            </div>
          </div>

          <div className="h-64 w-full pt-2">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={multiYearHorizonData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="activeGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#B8AEF5" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#B8AEF5" stopOpacity={0.0} />
                  </linearGradient>
                  <linearGradient id="eolGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#D8FF3E" stopOpacity={0.5} />
                    <stop offset="95%" stopColor="#D8FF3E" stopOpacity={0.0} />
                  </linearGradient>
                  <linearGradient id="obsoleteGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#202023" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#202023" stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f3" />
                <XAxis dataKey="year" tick={{ fontSize: 11, fill: '#71717A', fontWeight: 600 }} />
                <YAxis tick={{ fontSize: 11, fill: '#71717A', fontWeight: 600 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#202023',
                    borderRadius: '14px',
                    border: 'none',
                    color: '#fff',
                    fontSize: '12px',
                    fontWeight: 'bold',
                    boxShadow: '0 10px 25px -5px rgba(0,0,0,0.3)',
                  }}
                  itemStyle={{ color: '#D8FF3E' }}
                />
                <Area type="monotone" dataKey="active" stroke="#B8AEF5" strokeWidth={3} fillOpacity={1} fill="url(#activeGrad)" name="Active Units" />
                <Area type="monotone" dataKey="endOfSupport" stroke="#D8FF3E" strokeWidth={3} fillOpacity={1} fill="url(#eolGrad)" name="End of Support Wave" />
                <Area type="monotone" dataKey="obsolete" stroke="#202023" strokeWidth={2.5} fillOpacity={1} fill="url(#obsoleteGrad)" name="Obsolescence Risk" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* OEM Vendor Breakdown (4 cols) */}
        <div className="lg:col-span-4 bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center gap-2">
              <PieChartIcon className="w-4 h-4 text-[#202023]" />
              <h2 className="text-base font-extrabold text-[#202023]">OEM Manufacturer Share</h2>
            </div>
            <p className="text-xs text-zinc-500 font-medium mt-0.5">Asset concentration across automation vendors</p>
          </div>

          <div className="h-44 w-full flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={oemChartData}
                  cx="50%"
                  cy="50%"
                  innerRadius={48}
                  outerRadius={72}
                  paddingAngle={4}
                  dataKey="count"
                >
                  {oemChartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} stroke="transparent" />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#202023',
                    borderRadius: '12px',
                    border: 'none',
                    color: '#fff',
                    fontSize: '11px',
                    fontWeight: 'bold',
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>

          <div className="space-y-2 pt-1 border-t border-zinc-100">
            {oemChartData.slice(0, 4).map((oem) => (
              <div key={oem.name} className="flex items-center justify-between text-xs">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: oem.color }} />
                  <span className="font-bold text-[#202023]">{oem.name}</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="font-extrabold text-[#202023]">{oem.count}</span>
                  <span className="text-[10px] text-red-500 font-bold bg-red-50 px-1.5 py-0.5 rounded">
                    {oem.critical} Crit
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 4. ROW 3: AI Swarm Velocity Chart + Multi-Plant Risk Heatmap */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* AI Swarm Velocity Chart (6 cols) */}
        <div className="lg:col-span-6 bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <div className="flex items-center gap-2">
                <Bot className="w-4 h-4 text-[#202023]" />
                <h2 className="text-base font-extrabold text-[#202023]">AI Agent Swarm Throughput</h2>
              </div>
              <p className="text-xs text-zinc-500 font-medium mt-0.5">
                Weekly autonomous research and evidence synthesis activity
              </p>
            </div>
            <span className="px-3 py-1 rounded-full bg-[#D8FF3E]/30 text-[#202023] text-xs font-black">
              4/4 Swarm Live
            </span>
          </div>

          <div className="h-56 w-full pt-2">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={swarmVelocityData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f3" />
                <XAxis dataKey="day" tick={{ fontSize: 11, fill: '#71717A', fontWeight: 600 }} />
                <YAxis tick={{ fontSize: 11, fill: '#71717A', fontWeight: 600 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#202023',
                    borderRadius: '14px',
                    border: 'none',
                    color: '#fff',
                    fontSize: '12px',
                    fontWeight: 'bold',
                  }}
                />
                <Bar dataKey="scout" fill="#202023" radius={[4, 4, 0, 0]} name="Scout (Cataloged)" />
                <Bar dataKey="sage" fill="#B8AEF5" radius={[4, 4, 0, 0]} name="Sage (Researched)" />
                <Bar dataKey="swap" fill="#D8FF3E" radius={[4, 4, 0, 0]} name="Swap (Alternatives)" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Multi-Plant Facility Risk Heatmap (6 cols) */}
        <div className="lg:col-span-6 bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <div className="flex items-center gap-2">
                <Factory className="w-4 h-4 text-[#202023]" />
                <h2 className="text-base font-extrabold text-[#202023]">Facility Health Comparison</h2>
              </div>
              <p className="text-xs text-zinc-500 font-medium mt-0.5">
                Cross-plant equipment risk and AI coverage benchmarking
              </p>
            </div>
            <button
              onClick={() => navigate('/plants')}
              className="text-xs font-extrabold text-[#202023] hover:underline flex items-center gap-1"
            >
              View Plants <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="space-y-3.5 pt-1">
            {plantRiskData.map((plant) => (
              <div
                key={plant.plant}
                onClick={() => navigate('/plants')}
                className="p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60 hover:bg-zinc-100 transition-all cursor-pointer space-y-2"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-extrabold text-[#202023]">{plant.plant}</span>
                    <span className="text-[10px] font-bold text-zinc-400">{plant.tracked} Assets</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-black bg-red-100 text-red-700">
                      {plant.critical} Critical
                    </span>
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-black bg-amber-100 text-amber-800">
                      {plant.high} High
                    </span>
                  </div>
                </div>

                {/* Progress bar */}
                <div className="space-y-1">
                  <div className="flex items-center justify-between text-[11px] font-bold text-zinc-500">
                    <span>AI Research Coverage</span>
                    <span className="text-[#202023] font-black">{plant.coverage}%</span>
                  </div>
                  <div className="h-1.5 w-full bg-zinc-200 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-[#B8AEF5] rounded-full"
                      style={{ width: `${plant.coverage}%` }}
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 5. ROW 4: Action Required & Live Expiry Radar */}
      <div className="bg-white p-6 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-red-600" />
              <h2 className="text-base font-extrabold text-[#202023]">Action Required (Critical Sunsets)</h2>
            </div>
            <p className="text-xs text-zinc-500 font-medium mt-0.5">
              High-priority equipment approaching End-of-Support with verified drop-in alternatives available
            </p>
          </div>

          <button
            onClick={() => navigate('/alerts')}
            className="px-4 py-1.5 rounded-full bg-zinc-100 hover:bg-zinc-200 text-[#202023] text-xs font-bold transition-all cursor-pointer"
          >
            View All Alerts →
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 pt-1">
          <div
            onClick={() => navigate('/equipment')}
            className="p-4 rounded-[20px] bg-red-50/40 border border-red-200/80 hover:shadow-md transition-all cursor-pointer flex flex-col justify-between space-y-3"
          >
            <div>
              <div className="flex items-center justify-between">
                <span className="text-xs font-extrabold text-[#202023]">Emerson C300 Controller</span>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-black bg-red-100 text-red-700">
                  CRITICAL
                </span>
              </div>
              <p className="text-[11px] text-zinc-500 mt-1 font-medium">Plant A (Texas Refining) • Part #CC-PCNT01</p>
              <div className="mt-2 text-xs font-bold text-red-600 flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5" /> End of Support: 20 May 2027
              </div>
            </div>
            <div className="pt-2 border-t border-red-200/60 flex items-center justify-between text-xs font-bold text-[#202023]">
              <span className="text-emerald-700 bg-emerald-100/70 px-2 py-0.5 rounded-md text-[10px]">
                Swap Alternative Found
              </span>
              <span className="hover:underline flex items-center gap-1">Inspect 360 →</span>
            </div>
          </div>

          <div
            onClick={() => navigate('/equipment')}
            className="p-4 rounded-[20px] bg-amber-50/40 border border-amber-200/80 hover:shadow-md transition-all cursor-pointer flex flex-col justify-between space-y-3"
          >
            <div>
              <div className="flex items-center justify-between">
                <span className="text-xs font-extrabold text-[#202023]">Siemens S7-400 CPU 414-3</span>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-black bg-amber-100 text-amber-800">
                  HIGH RISK
                </span>
              </div>
              <p className="text-[11px] text-zinc-500 mt-1 font-medium">Gulf Coast Unit • Part #6ES7414-3EM07</p>
              <div className="mt-2 text-xs font-bold text-amber-700 flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5" /> End of Service: 14 Oct 2026
              </div>
            </div>
            <div className="pt-2 border-t border-amber-200/60 flex items-center justify-between text-xs font-bold text-[#202023]">
              <span className="text-[#6754d6] bg-[#B8AEF5]/20 px-2 py-0.5 rounded-md text-[10px]">
                Sage Bulletin Verified
              </span>
              <span className="hover:underline flex items-center gap-1">Inspect 360 →</span>
            </div>
          </div>

          <div
            onClick={() => navigate('/equipment')}
            className="p-4 rounded-[20px] bg-[#B8AEF5]/10 border border-[#B8AEF5]/40 hover:shadow-md transition-all cursor-pointer flex flex-col justify-between space-y-3"
          >
            <div>
              <div className="flex items-center justify-between">
                <span className="text-xs font-extrabold text-[#202023]">Honeywell Experion C200</span>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-black bg-[#D8FF3E] text-[#202023]">
                  ACTION READY
                </span>
              </div>
              <p className="text-[11px] text-zinc-500 mt-1 font-medium">Ohio Valley Site • Part #TC-FPDXX2</p>
              <div className="mt-2 text-xs font-bold text-[#202023] flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5" /> Migration Target: Experion C300-II
              </div>
            </div>
            <div className="pt-2 border-t border-[#B8AEF5]/30 flex items-center justify-between text-xs font-bold text-[#202023]">
              <span className="text-zinc-600 bg-zinc-200/70 px-2 py-0.5 rounded-md text-[10px]">
                Pin-Compatible
              </span>
              <span className="hover:underline flex items-center gap-1">Inspect 360 →</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

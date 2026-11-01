import React, { useEffect, useState } from 'react';
import { Bot, Terminal, RefreshCw, Database, Cpu, Activity, GitBranch, Bell } from 'lucide-react';
import { agentsApi } from '../services/api';
import { AgentCard, AgentRun } from '../types';

// -----------------------------------------------------------------------
// Static metadata for all 10 agents
// -----------------------------------------------------------------------
const AGENT_ICONS: Record<string, string> = {
  // Company Ingestion
  'Honeywell Excel Agent': '🏭',
  'Schneider Data Agent': '⚡',
  'Siemens Data Agent': '🔩',
  'ABB Data Agent': '🤖',
  'Universal Import Agent': '📂',
  // Data Intelligence
  'Normalization Agent': '🔧',
  'Scout': '🔎',
  // Lifecycle Intelligence
  'Sage': '📚',
  'Swap': '🔄',
  'Siren': '🚨',
  // Operations
  'Notification Agent': '🔔',
};

const AGENT_SUBTITLES: Record<string, string> = {
  'Honeywell Excel Agent': 'Excel / DCS Ingestor',
  'Schneider Data Agent': 'CSV / Excel Ingestor',
  'Siemens Data Agent': 'CSV / Excel Ingestor',
  'ABB Data Agent': 'CSV / Excel Ingestor',
  'Universal Import Agent': 'Fallback Ingestor',
  'Normalization Agent': 'Record Normalizer',
  'Scout': 'Inventory Intelligence',
  'Sage': 'Lifecycle Research',
  'Swap': 'Alternative Discovery',
  'Siren': 'Risk & Alerts',
  'Notification Agent': 'Alert Dispatcher',
};

// Group configuration — order determines display order
const AGENT_GROUPS: {
  key: string;
  label: string;
  icon: React.ReactNode;
  color: string;
  bg: string;
  border: string;
}[] = [
  {
    key: 'COMPANY_INGESTION',
    label: 'Company Ingestion',
    icon: <Database className="w-4 h-4" />,
    color: 'text-blue-700',
    bg: 'bg-blue-50',
    border: 'border-blue-200',
  },
  {
    key: 'DATA_INTELLIGENCE',
    label: 'Data Intelligence',
    icon: <Cpu className="w-4 h-4" />,
    color: 'text-violet-700',
    bg: 'bg-violet-50',
    border: 'border-violet-200',
  },
  {
    key: 'LIFECYCLE_INTELLIGENCE',
    label: 'Lifecycle Intelligence',
    icon: <GitBranch className="w-4 h-4" />,
    color: 'text-amber-700',
    bg: 'bg-amber-50',
    border: 'border-amber-200',
  },
  {
    key: 'OPERATIONS',
    label: 'Operations',
    icon: <Bell className="w-4 h-4" />,
    color: 'text-emerald-700',
    bg: 'bg-emerald-50',
    border: 'border-emerald-200',
  },
];

// -----------------------------------------------------------------------
// Agent Card Component
// -----------------------------------------------------------------------
interface AgentCardProps {
  agent: AgentCard;
}

const AgentCardItem: React.FC<AgentCardProps> = ({ agent }) => {
  const isRunning = agent.status === 'BUSY';

  return (
    <div className="bg-white rounded-[20px] border border-[#E2E4EA]/60 p-5 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] hover:shadow-[0_12px_32px_-8px_rgba(0,0,0,0.08)] hover:border-zinc-300 transition-all flex flex-col justify-between group min-h-[200px]">
      <div>
        <div className="flex items-center justify-between mb-3">
          <span className="text-xl p-2.5 rounded-xl bg-zinc-100 border border-zinc-200/60 group-hover:bg-[#202023] group-hover:text-white transition-all">
            {AGENT_ICONS[agent.name] || '🤖'}
          </span>
          <span
            className={`px-2.5 py-0.5 rounded-full text-[10px] font-black border ${
              isRunning
                ? 'bg-[#B8AEF5]/20 text-[#6754d6] border-[#B8AEF5]/40 animate-pulse'
                : 'bg-[#D8FF3E]/20 text-[#202023] border-[#D8FF3E]'
            }`}
          >
            ● {isRunning ? 'RUNNING' : 'ONLINE'}
          </span>
        </div>

        <h3 className="text-sm font-black text-[#202023] uppercase tracking-wider leading-tight">
          {agent.name}
        </h3>
        <p className="text-[11px] text-zinc-500 font-bold mt-0.5">
          {AGENT_SUBTITLES[agent.name] || agent.title}
        </p>
        <p className="text-[11px] text-zinc-400 mt-1.5 font-medium leading-relaxed line-clamp-2">
          {agent.current_task || 'Ready for dispatch'}
        </p>
      </div>

      <div className="mt-4 pt-3 border-t border-zinc-100 flex items-center justify-between text-[11px]">
        <span className="text-zinc-400 font-medium">Jobs:</span>
        <span className="font-extrabold text-[#202023] bg-zinc-100 px-2 py-0.5 rounded-full">
          {agent.actions_today}
        </span>
      </div>
    </div>
  );
};

// -----------------------------------------------------------------------
// Main Agents Page
// -----------------------------------------------------------------------
export const AgentsPage: React.FC = () => {
  const [agents, setAgents] = useState<AgentCard[]>([]);
  const [runs, setRuns] = useState<AgentRun[]>([]);

  const loadAgentData = async () => {
    try {
      const [cards, agentRuns] = await Promise.all([agentsApi.getCards(), agentsApi.getRuns()]);
      setAgents(cards);
      setRuns(agentRuns);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadAgentData();
    const interval = setInterval(loadAgentData, 4000);
    return () => clearInterval(interval);
  }, []);

  const onlineCount = agents.filter((a) => a.status !== 'OFFLINE' && a.status !== 'ERROR').length;
  const busyCount = agents.filter((a) => a.status === 'BUSY').length;

  // -----------------------------------------------------------------------
  // Activity feed helpers
  // -----------------------------------------------------------------------
  const getActivityDescription = (run: AgentRun): string => {
    const jt = run.job_type;
    if (jt === 'COMPANY_FILE_INGESTION') {
      const rows = run.output_data?.normalized_count;
      return rows ? `${rows} records extracted from file` : 'File ingestion completed';
    }
    if (jt === 'RECORD_NORMALIZATION') {
      const count = run.output_data?.normalized_count;
      return count ? `${count} records normalized` : 'Normalization completed';
    }
    if (jt === 'INVENTORY_NORMALIZATION') return 'Inventory analyzed, search queries generated';
    if (jt === 'LIFECYCLE_RESEARCH') return 'Lifecycle research completed with evidence synthesis';
    if (jt === 'ALTERNATIVE_MATCHING') return 'Replacement alternatives discovered';
    if (jt === 'RISK_EVALUATION') return 'Lifecycle risk thresholds evaluated';
    if (jt === 'ALERT_DISPATCH') return 'Lifecycle alerts dispatched via in-app channel';
    return 'Agent task completed';
  };

  return (
    <div className="space-y-8 max-w-[1520px] mx-auto pb-12">
      {/* ---------------------------------------------------------------- */}
      {/* 1. Page Header                                                   */}
      {/* ---------------------------------------------------------------- */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-[#202023]">
            AI Agent Operations
          </h1>
          <p className="text-sm text-zinc-500 font-medium mt-0.5">
            Specialized multi-agent industrial equipment platform coordinated via LangGraph
          </p>
        </div>

        {/* Live Swarm Status Chip */}
        <div className="flex items-center gap-3 px-4 py-2 bg-white rounded-full border border-[#E2E4EA] shadow-xs text-xs font-bold text-[#202023]">
          <span className="flex items-center gap-1.5 text-emerald-600">
            <span className="w-2.5 h-2.5 rounded-full bg-[#D8FF3E] animate-pulse" />
            {onlineCount}/{agents.length || 11} Online
          </span>
          <span className="text-zinc-200">|</span>
          <span className="text-[#202023]">{runs.length || 0} Actions</span>
          <span className="text-zinc-200">|</span>
          <span className={busyCount > 0 ? 'text-violet-600' : 'text-zinc-400'}>
            {busyCount > 0 ? `${busyCount} Running` : '0 Faults'}
          </span>
        </div>
      </div>

      {/* ---------------------------------------------------------------- */}
      {/* 2. Agent Pipeline Flow Banner                                    */}
      {/* ---------------------------------------------------------------- */}
      <div className="bg-white rounded-[20px] border border-[#E2E4EA]/60 px-6 py-4 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)]">
        <p className="text-[11px] font-bold text-zinc-400 uppercase tracking-widest mb-2">
          Pipeline Flow
        </p>
        <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-bold">
          {[
            { label: 'Honeywell / Schneider / Siemens / ABB / Universal', color: 'bg-blue-100 text-blue-700' },
            { label: '→', color: '' },
            { label: 'Normalization', color: 'bg-violet-100 text-violet-700' },
            { label: '→', color: '' },
            { label: 'Scout', color: 'bg-violet-100 text-violet-700' },
            { label: '→', color: '' },
            { label: 'Sage', color: 'bg-amber-100 text-amber-700' },
            { label: '→', color: '' },
            { label: 'Swap', color: 'bg-amber-100 text-amber-700' },
            { label: '→', color: '' },
            { label: 'Siren', color: 'bg-amber-100 text-amber-700' },
            { label: '→', color: '' },
            { label: 'Notification', color: 'bg-emerald-100 text-emerald-700' },
          ].map((step, i) =>
            step.color ? (
              <span key={i} className={`px-2.5 py-1 rounded-full ${step.color}`}>
                {step.label}
              </span>
            ) : (
              <span key={i} className="text-zinc-300 text-base font-light">
                {step.label}
              </span>
            )
          )}
        </div>
      </div>

      {/* ---------------------------------------------------------------- */}
      {/* 3. Agent Groups                                                  */}
      {/* ---------------------------------------------------------------- */}
      {AGENT_GROUPS.map((group) => {
        const groupAgents = agents.filter((a) => a.agent_group === group.key);
        // While loading, render skeleton placeholders
        if (agents.length === 0) return null;

        return (
          <div key={group.key}>
            {/* Group Header */}
            <div className={`flex items-center gap-2 mb-4 px-3 py-2 rounded-xl ${group.bg} border ${group.border} w-fit`}>
              <span className={group.color}>{group.icon}</span>
              <span className={`text-xs font-black uppercase tracking-widest ${group.color}`}>
                {group.label}
              </span>
              <span className={`ml-1 text-[10px] font-bold ${group.color} opacity-60`}>
                ({groupAgents.length} agents)
              </span>
            </div>

            {/* Agent Cards Grid */}
            <div className={`grid gap-4 ${
              group.key === 'COMPANY_INGESTION'
                ? 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5'
                : group.key === 'LIFECYCLE_INTELLIGENCE'
                ? 'grid-cols-1 sm:grid-cols-3'
                : 'grid-cols-1 sm:grid-cols-2'
            }`}>
              {groupAgents.map((agent) => (
                <AgentCardItem key={agent.name} agent={agent} />
              ))}
            </div>
          </div>
        );
      })}

      {/* ---------------------------------------------------------------- */}
      {/* 4. Real-Time Agent Activity Feed (existing component, extended)  */}
      {/* ---------------------------------------------------------------- */}
      <div className="bg-white rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] overflow-hidden">
        <div className="p-6 bg-zinc-50/70 border-b border-zinc-100 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Terminal className="w-4 h-4 text-zinc-600" />
            <h2 className="text-base font-extrabold text-[#202023]">Agent Activity</h2>
            <span className="text-[10px] text-zinc-400 font-medium ml-1">Live feed from all 11 agents</span>
          </div>
          <button
            onClick={loadAgentData}
            className="p-2 rounded-full bg-white border border-[#E2E4EA] text-[#202023] hover:bg-zinc-100 transition-colors cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
          </button>
        </div>

        <div className="divide-y divide-zinc-100">
          {runs.length === 0 ? (
            <div className="p-8 text-center text-zinc-400 text-xs font-medium">
              No recent agent activity logs recorded yet.
            </div>
          ) : (
            runs.slice(0, 12).map((run) => {
              const groupKey = (run as any).agent_group as string | undefined;
              const groupMeta = AGENT_GROUPS.find((g) => g.key === groupKey);

              return (
                <div
                  key={run.id}
                  className="p-4 hover:bg-zinc-50/70 transition-colors flex items-center justify-between gap-4"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    {/* Agent avatar */}
                    <div className="w-8 h-8 rounded-full bg-[#202023] text-[#D8FF3E] flex items-center justify-center font-bold text-[10px] shrink-0">
                      {AGENT_ICONS[run.agent_name] || run.agent_name.slice(0, 2).toUpperCase()}
                    </div>
                    <div className="min-w-0">
                      <div className="text-xs font-bold text-[#202023] truncate flex items-center gap-2">
                        {run.agent_name}
                        {groupMeta && (
                          <span className={`px-1.5 py-0.5 rounded text-[9px] font-black ${groupMeta.bg} ${groupMeta.color}`}>
                            {groupMeta.label}
                          </span>
                        )}
                        <span className="font-mono text-zinc-400 text-[10px]">{run.job_type}</span>
                      </div>
                      <div className="text-[11px] text-zinc-500 font-medium mt-0.5">
                        → {getActivityDescription(run)}
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-3 shrink-0">
                    <span className="px-2.5 py-0.5 rounded-full text-[10px] font-black bg-[#D8FF3E]/20 text-[#202023] border border-[#D8FF3E]">
                      {run.status}
                    </span>
                    <span className="text-[11px] text-zinc-400 font-mono font-bold">
                      {new Date(run.started_at).toLocaleTimeString()}
                    </span>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
};

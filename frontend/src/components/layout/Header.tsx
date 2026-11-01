import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Bell, ChevronDown } from 'lucide-react';
import { User } from '../../types';

interface HeaderProps {
  user: User | null;
  onLogout: () => void;
  selectedPlant: string;
  onPlantChange: (plantId: string) => void;
  plants: { id: string; name: string }[];
}

export const Header: React.FC<HeaderProps> = ({
  user,
  onLogout,
  selectedPlant,
  onPlantChange,
  plants,
}) => {
  const navigate = useNavigate();

  return (
    <header className="h-16 px-6 sm:px-8 flex items-center justify-between bg-transparent shrink-0">
      {/* Left: User Profile Snippet (Flux exact style) */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-[#B8AEF5] to-[#D8FF3E] flex items-center justify-center text-[#202023] font-bold text-xs shadow-xs">
          K
        </div>
        <div className="text-left">
          <div className="flex items-center gap-1.5">
            <span className="text-xs font-bold text-[#202023] leading-tight">Kishan (Admin)</span>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
          </div>
          <div className="text-[11px] text-slate-400 font-medium">admin@neobram.com</div>
        </div>
      </div>

      {/* Right: Search, Notification Bell, Date & Plant Controls */}
      <div className="flex items-center gap-3">
        {/* Minimal Rounded Search Bar */}
        <div className="relative hidden md:block w-48 lg:w-64">
          <Search className="w-3.5 h-3.5 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            placeholder="Search..."
            className="w-full pl-9 pr-4 py-2 text-xs bg-white border border-[#E2E4EA] rounded-full focus:outline-none focus:ring-2 focus:ring-[#B8AEF5] placeholder:text-slate-400 font-medium shadow-xs"
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                navigate(`/equipment?search=${encodeURIComponent((e.target as HTMLInputElement).value)}`);
              }
            }}
          />
        </div>

        {/* Circular Notification Bell with Lime Dot */}
        <button
          onClick={() => navigate('/alerts')}
          className="relative w-10 h-10 rounded-full bg-white border border-[#E2E4EA] shadow-card hover:bg-slate-50 flex items-center justify-center text-[#202023] transition-colors cursor-pointer"
          title="Alerts"
        >
          <Bell className="w-4 h-4" />
          <span className="absolute top-2.5 right-2.5 w-2 h-2 bg-[#D8FF3E] border border-[#202023] rounded-full" />
        </button>

        {/* Date Display */}
        <span className="hidden lg:inline text-xs font-semibold text-slate-500">
          {new Date().toLocaleDateString('en-US', { day: 'numeric', month: 'long', year: 'numeric' })}
        </span>

        {/* Plant / Time Filter Dropdown */}
        <div className="relative">
          <select
            value={selectedPlant}
            onChange={(e) => onPlantChange(e.target.value)}
            className="appearance-none bg-white border border-[#E2E4EA] pl-3.5 pr-8 py-2 rounded-full text-xs font-bold text-[#202023] shadow-card focus:outline-none cursor-pointer"
          >
            <option value="all">All Plants</option>
            {plants.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
          <ChevronDown className="w-3.5 h-3.5 absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none" />
        </div>
      </div>
    </header>
  );
};

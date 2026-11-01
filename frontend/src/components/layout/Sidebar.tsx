import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutGrid,
  Factory,
  Cpu,
  Sparkles,
  Bot,
  Bell,
  FileBarChart,
  UploadCloud,
  Settings as SettingsIcon,
  Zap,
} from 'lucide-react';

const navigationItems = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutGrid, badge: '3' },
  { name: 'Equipment', href: '/equipment', icon: Cpu },
  { name: 'Plants', href: '/plants', icon: Factory },
  { name: 'Research', href: '/research', icon: Sparkles },
  { name: 'AI Agents', href: '/agents', icon: Bot },
  { name: 'Alerts', href: '/alerts', icon: Bell, badge: '1' },
  { name: 'Reports', href: '/reports', icon: FileBarChart },
  { name: 'Import Data', href: '/import', icon: UploadCloud },
  { name: 'Settings', href: '/settings', icon: SettingsIcon },
];

export const Sidebar: React.FC = () => {
  return (
    <aside className="w-[240px] bg-[#202023] text-white flex flex-col flex-shrink-0 select-none justify-between min-h-screen h-screen sticky top-0 p-4 border-r border-[#2d2d32] z-30">
      <div className="space-y-6">
        {/* Brand Logo Header */}
        <div className="flex items-center gap-2.5 px-3 pt-2 pb-1">
          <div className="w-7 h-7 rounded-lg bg-gradient-to-tr from-[#B8AEF5] to-[#D8FF3E] flex items-center justify-center text-[#202023] font-black shadow-lime-glow">
            <span className="text-sm font-mono">✦</span>
          </div>
          <span className="text-lg font-extrabold tracking-tight text-white font-sans lowercase">
            neobram
          </span>
        </div>

        {/* Navigation Items */}
        <nav className="space-y-1.5">
          {navigationItems.map((item) => (
            <NavLink
              key={item.name}
              to={item.href}
              className={({ isActive }) =>
                `flex items-center justify-between px-3.5 py-2.5 rounded-full text-xs font-semibold transition-all ${
                  isActive
                    ? 'bg-white text-[#202023] font-bold shadow-md'
                    : 'text-white/70 hover:text-white hover:bg-white/10'
                }`
              }
            >
              <div className="flex items-center gap-3">
                <item.icon className="w-4 h-4 shrink-0" />
                <span>{item.name}</span>
              </div>
              {item.badge && (
                <span className="w-5 h-5 rounded-full bg-[#D8FF3E] text-[#202023] text-[10px] font-black flex items-center justify-center shadow-xs">
                  {item.badge}
                </span>
              )}
            </NavLink>
          ))}
        </nav>
      </div>

      {/* Bottom Promo Card */}
      <div className="p-4 rounded-3xl bg-[#D8FF3E] text-[#202023] relative overflow-hidden shadow-card">
        <div className="flex items-center gap-2 mb-1.5">
          <div className="w-5 h-5 rounded-full bg-[#202023] text-[#D8FF3E] flex items-center justify-center text-xs">
            ⚡
          </div>
          <span className="text-xs font-black tracking-tight">NVIDIA NIM Pro</span>
        </div>
        <p className="text-[11px] text-[#202023]/80 leading-snug font-medium">
          Llama-3.3-70b multi-agent reasoning active.
        </p>
        <NavLink
          to="/settings"
          className="mt-3 w-full py-2 rounded-2xl bg-[#202023] hover:bg-[#161618] text-white text-xs font-bold flex items-center justify-center transition-all cursor-pointer shadow-md"
        >
          Manage Engine
        </NavLink>
      </div>
    </aside>
  );
};

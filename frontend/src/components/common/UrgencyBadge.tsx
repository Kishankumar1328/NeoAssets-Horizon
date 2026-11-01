import React from 'react';
import { UrgencyLevel } from '../../types';

interface UrgencyBadgeProps {
  urgency: UrgencyLevel | string;
  size?: 'sm' | 'md' | 'lg';
}

export const UrgencyBadge: React.FC<UrgencyBadgeProps> = ({ urgency, size = 'sm' }) => {
  const norm = urgency.toUpperCase();

  const styles = {
    CRITICAL: 'bg-red-50 text-red-700 border-red-200 ring-1 ring-red-300/50',
    HIGH: 'bg-orange-50 text-orange-700 border-orange-200 ring-1 ring-orange-300/50',
    MEDIUM: 'bg-amber-50 text-amber-700 border-amber-200 ring-1 ring-amber-300/50',
    LOW: 'bg-emerald-50 text-emerald-700 border-emerald-200 ring-1 ring-emerald-300/50',
    UNKNOWN: 'bg-slate-100 text-slate-600 border-slate-200 ring-1 ring-slate-300/50',
  }[norm] || 'bg-slate-100 text-slate-600 border-slate-200';

  const dotColor = {
    CRITICAL: 'bg-red-500 animate-pulse',
    HIGH: 'bg-orange-500',
    MEDIUM: 'bg-amber-500',
    LOW: 'bg-emerald-500',
    UNKNOWN: 'bg-slate-400',
  }[norm] || 'bg-slate-400';

  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-xs px-2.5 py-1',
    lg: 'text-sm px-3 py-1.5',
  }[size];

  return (
    <span className={`inline-flex items-center gap-1.5 font-semibold rounded-full border shadow-xs ${sizeClasses} ${styles}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${dotColor}`} />
      {norm}
    </span>
  );
};

import React from 'react';

interface StatusBadgeProps {
  status: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  const norm = status?.toUpperCase() || 'UNKNOWN';

  const styles = {
    ACTIVE: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    END_OF_SALE: 'bg-amber-50 text-amber-700 border-amber-200',
    END_OF_SUPPORT: 'bg-orange-50 text-orange-700 border-orange-200',
    END_OF_SERVICE: 'bg-rose-50 text-rose-700 border-rose-200',
    OBSOLETE: 'bg-red-100 text-red-800 border-red-300',
    UNKNOWN: 'bg-slate-100 text-slate-600 border-slate-200',
    OPERATIONAL: 'bg-blue-50 text-blue-700 border-blue-200',
    MAINTENANCE: 'bg-purple-50 text-purple-700 border-purple-200',
  }[norm] || 'bg-slate-100 text-slate-600 border-slate-200';

  const labels: Record<string, string> = {
    ACTIVE: 'Active Production',
    END_OF_SALE: 'End of Sale',
    END_OF_SUPPORT: 'End of Support',
    END_OF_SERVICE: 'End of Service',
    OBSOLETE: 'Obsolete',
    UNKNOWN: 'Status Unknown',
    OPERATIONAL: 'Operational',
  };

  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${styles}`}>
      {labels[norm] || norm.replace(/_/g, ' ')}
    </span>
  );
};

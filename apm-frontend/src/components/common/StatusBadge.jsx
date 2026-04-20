import React from 'react';
import { CheckCircle2, AlertTriangle, XCircle } from 'lucide-react';

const StatusBadge = ({ status }) => {
  const configs = {
    Healthy: {
      color: 'bg-green-500/10 text-green-500 border-green-500/20',
      glow: 'shadow-[0_0_10px_rgba(34,197,94,0.3)]',
      icon: CheckCircle2,
      label: 'Healthy'
    },
    Warning: {
      color: 'bg-amber-500/10 text-amber-500 border-amber-500/20',
      glow: 'shadow-[0_0_10px_rgba(245,158,11,0.3)]',
      icon: AlertTriangle,
      label: 'Warning'
    },
    Down: {
      color: 'bg-red-500/10 text-red-500 border-red-500/20',
      glow: 'shadow-[0_0_10px_rgba(239,68,68,0.3)]',
      icon: XCircle,
      label: 'Down'
    }
  };

  const config = configs[status] || configs.Healthy;
  const Icon = config.icon;

  return (
    <div className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-[10px] font-bold uppercase tracking-widest ${config.color} ${config.glow} transition-all duration-300`}>
      <Icon className="w-3 h-3" />
      <span className="relative">
        {config.label}
        <span className="absolute -left-1 -top-1 w-1 h-1 bg-current rounded-full animate-ping opacity-75"></span>
      </span>
    </div>
  );
};

export default StatusBadge;

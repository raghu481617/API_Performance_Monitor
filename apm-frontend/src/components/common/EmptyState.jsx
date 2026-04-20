import React from 'react';
import { Database, Plus } from 'lucide-react';

const EmptyState = ({ title = "No data available", description = "Connect your first service to start monitoring performance.", actionLabel = "New Project", onAction }) => {
  return (
    <div className="flex flex-col items-center justify-center py-12 px-4 text-center border-2 border-dashed border-slate-800 rounded-2xl bg-slate-900/20">
      <div className="w-16 h-16 bg-slate-800 rounded-full flex items-center justify-center mb-4 text-slate-500 shadow-inner">
        <Database className="w-8 h-8 opacity-50" />
      </div>
      <h4 className="text-lg font-bold text-white mb-2 tracking-tight">{title}</h4>
      <p className="text-sm text-slate-500 max-w-xs mx-auto mb-6 font-medium">
        {description}
      </p>
      {onAction && (
        <button 
          onClick={onAction}
          className="flex items-center gap-2 px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-sm font-bold transition-all active:scale-95 shadow-lg shadow-blue-600/20"
        >
          <Plus className="w-4 h-4" />
          {actionLabel}
        </button>
      )}
    </div>
  );
};

export default EmptyState;

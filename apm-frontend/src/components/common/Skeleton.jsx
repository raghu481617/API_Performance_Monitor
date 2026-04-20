import React from 'react';

export const StatCardSkeleton = () => (
  <div className="bg-slate-900/60 border border-slate-800/50 rounded-xl p-6 animate-pulse">
    <div className="flex justify-between items-start mb-6">
      <div className="w-20 h-3 bg-slate-800 rounded"></div>
      <div className="w-12 h-5 bg-slate-800 rounded-lg"></div>
    </div>
    <div className="w-24 h-8 bg-slate-800 rounded-lg mb-4"></div>
    <div className="w-full h-1 bg-slate-800 rounded-full mt-2"></div>
  </div>
);

export const ProjectCardSkeleton = () => (
  <div className="bg-slate-900/60 border border-slate-800/50 rounded-xl p-6 animate-pulse">
    <div className="flex justify-between items-start mb-6">
      <div className="w-20 h-6 bg-slate-800 rounded-full"></div>
      <div className="w-8 h-8 bg-slate-800 rounded-xl"></div>
    </div>
    <div className="w-3/4 h-7 bg-slate-800 rounded-lg mb-4"></div>
    <div className="grid grid-cols-2 gap-4 border-t border-slate-800/50 pt-6 mt-4">
      <div className="space-y-2">
        <div className="w-10 h-2 bg-slate-800 rounded"></div>
        <div className="w-16 h-6 bg-slate-800 rounded-lg"></div>
      </div>
      <div className="space-y-2">
        <div className="w-10 h-2 bg-slate-800 rounded"></div>
        <div className="w-16 h-6 bg-slate-800 rounded-lg"></div>
      </div>
    </div>
  </div>
);

export const ChartSkeleton = () => (
  <div className="bg-slate-900/60 border border-slate-800/50 rounded-xl p-6 animate-pulse">
    <div className="flex justify-between items-center mb-8">
      <div className="w-48 h-4 bg-slate-800 rounded"></div>
      <div className="w-8 h-1 bg-slate-800 rounded-full"></div>
    </div>
    <div className="w-full h-[300px] bg-slate-800/30 rounded-xl border-b-2 border-l-2 border-slate-800/50"></div>
  </div>
);

export const TableSkeleton = ({ rows = 5 }) => (
  <div className="border border-slate-800/50 rounded-xl bg-slate-900/40 animate-pulse overflow-hidden">
    <div className="h-12 bg-slate-800/30 border-b border-slate-800/50"></div>
    {[...Array(rows)].map((_, i) => (
      <div key={i} className="h-16 flex items-center px-6 gap-8 border-b border-slate-800/50 last:border-0">
        <div className="w-48 h-3 bg-slate-800 rounded"></div>
        <div className="w-24 h-3 bg-slate-800 rounded"></div>
        <div className="w-16 h-3 bg-slate-800 rounded"></div>
        <div className="flex-1 h-3 bg-slate-800 rounded"></div>
      </div>
    ))}
  </div>
);

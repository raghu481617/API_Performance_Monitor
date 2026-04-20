import React, { useState, memo } from 'react';
import { useParams } from 'react-router-dom';
import Card from '../components/common/Card';
import Table from '../components/common/Table';
import { TableSkeleton } from '../components/common/Skeleton';
import { useProjectAudit } from '../hooks/useAudit';
import { useProject } from '../hooks/useProjects';
import { History, Search, Filter, Shield, User, Clock, ChevronLeft, ChevronRight } from 'lucide-react';

const Activity = () => {
  const { id } = useParams();
  const [skip, setSkip] = useState(0);
  const limit = 20;

  const { data: project } = useProject(id);
  const { data: auditData, isLoading, isError } = useProjectAudit(id, { limit, skip });

  const auditColumns = [
    { 
      header: 'User', 
      render: (row) => (
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded-full bg-slate-800 flex items-center justify-center border border-slate-700">
            <User className="w-3 h-3 text-slate-400" />
          </div>
          <span className="text-sm font-medium text-slate-200">{row.user_id}</span>
        </div>
      )
    },
    { 
      header: 'Action', 
      render: (row) => (
        <span className={`px-2 py-1 rounded text-[10px] font-black uppercase tracking-widest ${
          row.action.includes('DELETED') || row.action.includes('REMOVED') 
            ? 'bg-red-500/10 text-red-500 border border-red-500/20' 
            : 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
        }`}>
          {row.action.replace('_', ' ')}
        </span>
      )
    },
    { 
      header: 'Details', 
      render: (row) => (
        <div className="max-w-[200px] truncate">
          {Object.entries(row.metadata || {}).map(([key, val]) => (
            <span key={key} className="text-[10px] text-slate-500 font-medium">
              {key}: <span className="text-slate-300">{val}</span>
            </span>
          ))}
          {(!row.metadata || Object.keys(row.metadata).length === 0) && (
            <span className="text-slate-600 italic text-xs">No extra metadata</span>
          )}
        </div>
      )
    },
    { 
      header: 'Time', 
      render: (row) => (
        <div className="flex items-center gap-1.5 text-slate-500 font-mono text-[11px]">
          <Clock className="w-3 h-3" />
          {new Date(row.timestamp).toLocaleString()}
        </div>
      )
    },
  ];

  return (
    <div className="space-y-6 animate-in slide-in-from-bottom-4 duration-500">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight flex items-center gap-3">
            <History className="w-6 h-6 text-blue-500" />
            Audit Logs
          </h2>
          <p className="text-slate-400 mt-1 font-medium">
            System activity and administrative history for {project?.name || 'Project'}.
          </p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-800 text-[10px] font-black text-slate-500 uppercase tracking-widest">
          <Shield className="w-3.5 h-3.5 text-blue-500" />
          Immutable Audit Trail
        </div>
      </div>

      <Card className="p-0 overflow-hidden">
        <div className="p-4 border-b border-slate-800 bg-slate-900/30 flex items-center justify-between">
          <div className="relative w-64">
            <Search className="w-4 h-4 text-slate-600 absolute left-3 top-1/2 -translate-y-1/2" />
            <input 
              type="text" 
              placeholder="Filter actions..." 
              className="w-full bg-slate-950 border border-slate-800 rounded-lg py-1.5 pl-9 pr-4 text-xs text-slate-400 focus:outline-none focus:border-blue-500/50 transition-all"
            />
          </div>
          <button className="p-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-400 hover:text-white transition-all">
            <Filter className="w-4 h-4" />
          </button>
        </div>

        {isLoading ? (
          <TableSkeleton rows={10} />
        ) : isError ? (
          <div className="p-12 text-center text-red-500 font-bold">Failed to load audit logs.</div>
        ) : (
          <Table columns={auditColumns} data={auditData?.logs || []} />
        )}

        {/* Pagination */}
        <div className="p-4 border-t border-slate-800 flex items-center justify-between bg-slate-900/20">
          <p className="text-xs text-slate-500 font-bold uppercase tracking-widest">
            Showing {auditData?.logs?.length || 0} recent actions
          </p>
          <div className="flex items-center gap-2">
            <button 
              onClick={() => setSkip(Math.max(0, skip - limit))}
              disabled={skip === 0}
              className="p-1.5 rounded-lg bg-slate-800 border border-slate-700 text-slate-300 disabled:opacity-30 transition-all hover:bg-slate-700"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <button 
              onClick={() => setSkip(skip + limit)}
              disabled={(auditData?.logs?.length || 0) < limit}
              className="p-1.5 rounded-lg bg-slate-800 border border-slate-700 text-slate-300 disabled:opacity-30 transition-all hover:bg-slate-700"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-8">
        <Card className="bg-blue-600/5 border-blue-500/20 p-6">
          <h4 className="font-bold text-white mb-2 tracking-tight">Why Audit Logs?</h4>
          <p className="text-sm text-slate-400 leading-relaxed">
            Audit logs are essential for security and compliance. They track every change made to your project settings, team members, and alert configurations, ensuring you always know who changed what and when.
          </p>
        </Card>
        <Card className="bg-amber-600/5 border-amber-500/20 p-6">
          <h4 className="font-bold text-white mb-2 tracking-tight">Retention Policy</h4>
          <p className="text-sm text-slate-400 leading-relaxed">
            Administrative logs are currently retained for 90 days on the Professional plan. Enterprise customers enjoy 2-year retention and immutable export capabilities.
          </p>
        </Card>
      </div>
    </div>
  );
};

export default memo(Activity);

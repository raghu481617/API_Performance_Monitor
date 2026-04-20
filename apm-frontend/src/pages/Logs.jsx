import React, { useState, memo } from 'react';
import { useParams } from 'react-router-dom';
import Card from '../components/common/Card';
import Table from '../components/common/Table';
import { TableSkeleton } from '../components/common/Skeleton';
import { useEvents } from '../hooks/useEvents';
import { useProjects } from '../hooks/useProjects';
import { useWebSocket } from '../hooks/useWebSocket';
import { useQueryClient } from '@tanstack/react-query';
import { Search, Filter, Download, AlertCircle, ChevronLeft, ChevronRight, Zap } from 'lucide-react';

const Logs = () => {
  const { id: routeProjectId } = useParams();
  const queryClient = useQueryClient();
  const [filters, setFilters] = useState({
    page: 1,
    limit: 20,
    search: '',
  });

  const { data: projects } = useProjects();
  const projectId = routeProjectId;
  const project = projects?.find(p => (p.id || p._id) === projectId);

  const { data: eventsData, isLoading, isError, isPlaceholderData } = useEvents(projectId, filters);

  // Real-time log streaming
  const { isConnected, lastMessage } = useWebSocket(projectId);

  React.useEffect(() => {
    if (lastMessage?.type === 'new_event') {
      const newEvent = lastMessage.data;
      
      // Update cache by prepending the new event
      queryClient.setQueryData(['project-events', projectId, filters], (oldData) => {
        if (!oldData) return oldData;
        return {
          ...oldData,
          total: (oldData.total || 0) + 1,
          events: [newEvent, ...(oldData.events || [])].slice(0, filters.limit)
        };
      });
    }
  }, [lastMessage, projectId, queryClient, filters]);

  const logColumns = [
    { 
      header: 'Time', 
      render: (row) => <span className="text-slate-500 font-mono text-[11px]">{new Date(row.timestamp).toLocaleString()}</span>
    },
    { 
      header: 'Endpoint', 
      render: (row) => (
        <div className="flex items-center gap-2">
          <span className="px-1.5 py-0.5 rounded text-[10px] font-bold bg-slate-800 text-blue-400 border border-slate-700">{row.method}</span>
          <span className="font-medium text-slate-200">{row.endpoint}</span>
        </div>
      )
    },
    { 
      header: 'Status', 
      render: (row) => (
        <span className={`px-2 py-1 rounded text-xs font-bold ${
          row.status_code >= 500 ? 'bg-red-500/10 text-red-500' : 
          row.status_code >= 400 ? 'bg-amber-500/10 text-amber-500' :
          'bg-green-500/10 text-green-500'
        }`}>
          {row.status_code}
        </span>
      )
    },
    { 
      header: 'Latency', 
      render: (row) => `${(row.response_time_ms || 0).toFixed(0)}ms` 
    },
  ];

  const totalPages = Math.ceil((eventsData?.total || 0) / filters.limit);

  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div className="flex justify-between items-center">
        <div>
          <div className="flex items-center gap-3">
            <h2 className="text-2xl font-bold text-white tracking-tight">Request Logs</h2>
            {isConnected && (
              <div className="flex items-center gap-1.5 px-2 py-0.5 rounded-full bg-blue-500/10 text-blue-400 border border-blue-500/20 text-[10px] font-black uppercase tracking-widest animate-in fade-in zoom-in duration-500">
                <div className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse"></div>
                Live Stream
              </div>
            )}
          </div>
          <p className="text-slate-400 mt-1 font-medium">Historical audit of all incoming traffic for {project?.name || 'Project'}.</p>
        </div>
        <div className="flex gap-3">
          <button className="flex items-center gap-2 px-4 py-2 bg-slate-900 border border-slate-800 rounded-xl text-sm text-slate-300 hover:bg-slate-800 transition-all font-bold">
            <Filter className="w-4 h-4" />
            Filters
          </button>
          <button className="flex items-center gap-2 px-4 py-2 bg-slate-900 border border-slate-800 rounded-xl text-sm text-slate-300 hover:bg-slate-800 transition-all font-bold">
            <Download className="w-4 h-4" />
            Export
          </button>
        </div>
      </div>

      {isError && (
        <div className="flex items-center gap-3 p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-500">
          <AlertCircle className="w-5 h-5" />
          <p className="text-sm font-bold tracking-tight">Failed to fetch logs. Please check if the backend is running.</p>
        </div>
      )}

      <Card className="p-0 overflow-hidden border-slate-800">
        <div className="p-4 border-b border-slate-800 bg-slate-900/30 flex items-center gap-4">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-500 absolute left-4 top-1/2 -translate-y-1/2" />
            <input 
              type="text" 
              placeholder="Search by endpoint, status, or trace ID..." 
              value={filters.search}
              onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value, page: 1 }))}
              className="w-full bg-slate-900/50 border border-slate-800 rounded-xl py-2.5 pl-11 pr-4 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/50 transition-all"
            />
          </div>
          <div className="flex items-center gap-2">
            <span className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">
              Showing {eventsData?.events?.length || 0} of {eventsData?.total || 0} logs
            </span>
          </div>
        </div>
        
        {isLoading ? (
          <TableSkeleton rows={10} />
        ) : (
          <Table 
            columns={logColumns}
            data={eventsData?.events || []}
          />
        )}
        
        {!isLoading && eventsData?.events?.length > 0 && (
          <div className="p-4 border-t border-slate-800 flex items-center justify-between bg-slate-900/20">
            <p className="text-xs text-slate-500 font-medium">Page {filters.page} of {totalPages || 1}</p>
            <div className="flex items-center gap-2">
              <button 
                onClick={() => setFilters(prev => ({ ...prev, page: Math.max(1, prev.page - 1) }))}
                disabled={filters.page === 1}
                className="p-1.5 rounded-lg bg-slate-800 border border-slate-700 text-slate-300 disabled:opacity-30 transition-all"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button 
                onClick={() => setFilters(prev => ({ ...prev, page: Math.min(totalPages, prev.page + 1) }))}
                disabled={filters.page === totalPages}
                className="p-1.5 rounded-lg bg-slate-800 border border-slate-700 text-slate-300 disabled:opacity-30 transition-all"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
};

export default memo(Logs);

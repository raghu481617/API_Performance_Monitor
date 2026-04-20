import React, { memo } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Share2, MoreHorizontal, Globe } from 'lucide-react';
import Card from '../components/common/Card';
import StatCard from '../components/common/StatCard';
import Table from '../components/common/Table';
import { StatCardSkeleton, ChartSkeleton, TableSkeleton } from '../components/common/Skeleton';
import LatencyChart from '../components/charts/LatencyChart';
import RequestVolumeChart from '../components/charts/RequestVolumeChart';
import StatusBadge from '../components/common/StatusBadge';
import { useProject } from '../hooks/useProjects';
import { useProjectMetrics, useProjectTimeseries, useProjectEndpoints } from '../hooks/useMetrics';
import { useWebSocket } from '../hooks/useWebSocket';
import { useQueryClient } from '@tanstack/react-query';

const ProjectMonitor = () => {
  const { id } = useParams();
  const queryClient = useQueryClient();

  const { data: project, isLoading: isLoadingProject } = useProject(id);
  const { data: metrics, isLoading: isLoadingMetrics } = useProjectMetrics(id, '24h');
  const { data: timeseries, isLoading: isLoadingTimeseries } = useProjectTimeseries(id, '24h', '1h');
  const { data: endpoints, isLoading: isLoadingEndpoints } = useProjectEndpoints(id, '24h', 20);

  // Real-time updates
  const { isConnected, lastMessage } = useWebSocket(id);

  React.useEffect(() => {
    if (lastMessage?.type === 'metrics_update') {
      // Update metrics cache
      queryClient.setQueryData(['project-metrics', id, '24h'], lastMessage.data);
    }
    
    if (lastMessage?.type === 'new_event') {
      // Optionally trigger a refresh for timeseries or add to local list
      // For now, let's refetch timeseries to keep it accurate
      queryClient.invalidateQueries(['project-timeseries', id]);
    }
  }, [lastMessage, id, queryClient]);

  const endpointColumns = [
    { 
      header: 'Endpoint', 
      render: (row) => (
        <div className="flex items-center gap-2">
          <span className="px-1.5 py-0.5 rounded text-[10px] font-bold bg-slate-800 text-blue-400 border border-slate-700">{row.method || 'GET'}</span>
          <span className="font-medium text-slate-200">{row.endpoint}</span>
        </div>
      )
    },
    { header: 'Requests', accessor: 'requests' },
    { 
      header: 'Avg Latency', 
      render: (row) => `${(row.avg_ms || 0).toFixed(2)}ms` 
    },
    { 
      header: 'Error Rate', 
      render: (row) => (
        <span className={(row.error_rate || 0) > 1 ? 'text-red-400 font-bold' : 'text-green-400'}>
          {(row.error_rate || 0).toFixed(2)}%
        </span>
      )
    },
  ];

  return (
    <div className="space-y-8 animate-in slide-in-from-bottom-4 duration-700">
      {/* Breadcrumbs & Header */}
      <div className="flex flex-col gap-4">
        <Link to="/dashboard" className="flex items-center gap-2 text-slate-500 hover:text-blue-400 transition-colors text-sm font-bold uppercase tracking-wider">
          <ArrowLeft className="w-4 h-4" />
          Back to Dashboard
        </Link>
        
        <div className="flex justify-between items-end">
          <div className="flex items-center gap-4">
            <div className="w-16 h-16 bg-blue-600/10 rounded-2xl flex items-center justify-center border border-blue-500/20 shadow-xl">
              <Globe className="w-8 h-8 text-blue-500" />
            </div>
            <div>
              <div className="flex items-center gap-3 mb-1">
                <h2 className="text-3xl font-extrabold text-white tracking-tight">
                  {isLoadingProject ? 'Loading...' : project?.name}
                </h2>
                {!isLoadingProject && (
                  <div className="flex items-center gap-2">
                    <StatusBadge status={project?.status || 'Healthy'} />
                    <div className={`flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[10px] font-black uppercase tracking-widest border transition-all duration-500 ${
                      isConnected 
                        ? 'bg-green-500/10 text-green-500 border-green-500/20' 
                        : 'bg-red-500/10 text-red-500 border-red-500/20'
                    }`}>
                      <div className={`w-1.5 h-1.5 rounded-full ${isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`}></div>
                      {isConnected ? 'Real-time' : 'Disconnected'}
                    </div>
                  </div>
                )}
              </div>
              <p className="text-slate-400 font-medium tracking-tight">
                Monitoring project ID: <code className="text-blue-400 bg-blue-400/10 px-1.5 py-0.5 rounded text-xs">{id}</code>
              </p>
            </div>
          </div>
          <div className="flex gap-3">
            <button className="p-2.5 rounded-xl bg-slate-800 border border-slate-700 text-slate-400 hover:text-white hover:bg-slate-700 transition-all shadow-lg"><Share2 className="w-5 h-5" /></button>
            <button className="p-2.5 rounded-xl bg-slate-800 border border-slate-700 text-slate-400 hover:text-white hover:bg-slate-700 transition-all shadow-lg"><MoreHorizontal className="w-5 h-5" /></button>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {isLoadingMetrics ? (
          [...Array(4)].map((_, i) => <StatCardSkeleton key={i} />)
        ) : (
          <>
            <StatCard label="Live Requests" value={metrics?.total || 0} unit="total" trend="+0%" color="blue" />
            <StatCard label="P99 Latency" value={metrics?.p99?.toFixed(0) || 0} unit="ms" trend="0ms" color="amber" />
            <StatCard label="Error Rate" value={metrics?.error_rate?.toFixed(2) || 0} unit="%" trend="0%" color="red" />
            <StatCard label="Avg Latency" value={metrics?.avg_ms?.toFixed(0) || 0} unit="ms" color="green" />
          </>
        )}
      </div>

      {/* Latency Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {isLoadingTimeseries ? (
          <ChartSkeleton />
        ) : (
          <Card title="Latency Trends (ms)">
            <LatencyChart data={timeseries || []} />
          </Card>
        )}
        
        {isLoadingTimeseries ? (
          <ChartSkeleton />
        ) : (
          <Card title="Throughput (Requests)">
            <RequestVolumeChart data={timeseries || []} />
          </Card>
        )}
      </div>

      {/* Endpoints Table */}
      <div className="space-y-6">
        <h3 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
          Top Endpoints
          <span className="text-xs font-bold px-2 py-0.5 bg-slate-800 text-slate-500 rounded-full uppercase tracking-widest">Live</span>
        </h3>
        {isLoadingEndpoints ? (
          <TableSkeleton rows={4} />
        ) : (
          <Table columns={endpointColumns} data={endpoints || []} />
        )}
      </div>
    </div>
  );
};

export default memo(ProjectMonitor);

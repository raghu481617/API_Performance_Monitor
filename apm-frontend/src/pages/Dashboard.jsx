import React, { memo } from 'react';
import { Plus, LayoutGrid, List, AlertCircle, Zap } from 'lucide-react';
import Card from '../components/common/Card';
import StatCard from '../components/common/StatCard';
import ProjectCard from '../components/common/ProjectCard';
import { StatCardSkeleton, ProjectCardSkeleton, ChartSkeleton } from '../components/common/Skeleton';
import RequestVolumeChart from '../components/charts/RequestVolumeChart';
import { useProjects } from '../hooks/useProjects';
import { useOverview } from '../hooks/useOverview';
import { TIME_SERIES_DATA } from '../utils/constants';
import CreateProjectModal from '../components/modals/CreateProjectModal';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const RecentIncidents = memo(({ alerts }) => (
  <Card title="Recent Incidents">
    <div className="space-y-4">
      {alerts.length > 0 ? (
        alerts.map((alert) => (
          <div key={alert.id} className="flex gap-4 items-start pb-4 border-b border-slate-800 last:border-0 last:pb-0 group cursor-pointer">
            <div className={`w-2 h-2 rounded-full mt-2 flex-shrink-0 shadow-lg ${alert.severity === 'critical' ? 'bg-red-500 shadow-red-500/50' : 'bg-amber-500 shadow-amber-500/50'}`}></div>
            <div className="flex-1">
              <p className="text-sm font-bold text-slate-200 group-hover:text-blue-400 transition-colors">{alert.title}</p>
              <p className="text-[11px] text-slate-500 mt-1 font-medium">{alert.time} • {alert.project}</p>
            </div>
          </div>
        ))
      ) : (
        <div className="py-8 text-center">
          <p className="text-xs text-slate-500 font-bold uppercase tracking-widest">No Recent Incidents</p>
        </div>
      )}
    </div>
  </Card>
));

const Dashboard = () => {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const navigate = useNavigate();
  const { data: projects, isLoading: isLoadingProjects, isError: isErrorProjects } = useProjects();
  const { data: overview, isLoading: isLoadingOverview, isError: isErrorOverview } = useOverview();

  const isLoading = isLoadingProjects || isLoadingOverview;
  const isEmpty = !isLoading && (!projects || projects.length === 0);

  return (
    <div className="space-y-8 animate-in fade-in duration-700">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-3xl font-extrabold text-white tracking-tight">System Dashboard</h2>
          <p className="text-slate-400 mt-1 font-medium">Real-time performance overview across all services.</p>
        </div>
        <button 
          onClick={() => setIsModalOpen(true)}
          className="bg-blue-600 hover:bg-blue-700 active:scale-95 text-white px-6 py-2.5 rounded-xl font-bold flex items-center gap-2 transition-all shadow-lg shadow-blue-600/20 group"
        >
          <Plus className="w-5 h-5 group-hover:rotate-90 transition-transform" />
          New Project
        </button>
      </div>

      <CreateProjectModal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} />

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {isLoadingOverview ? (
          [...Array(4)].map((_, i) => <StatCardSkeleton key={i} />)
        ) : (
          <>
            <StatCard 
              label="Total Requests" 
              value={overview?.stats?.total_requests || '0'} 
              unit="fleet" 
              color="blue" 
            />
            <StatCard 
              label="Avg Error Rate" 
              value={overview?.stats?.error_rate || '0.00'} 
              unit="%" 
              color="red" 
            />
            <StatCard 
              label="Avg Latency" 
              value={overview?.stats?.avg_latency || '0'} 
              unit="ms" 
              color="amber" 
            />
            <StatCard 
              label="Active Alerts" 
              value={overview?.stats?.active_alerts || '0'} 
              unit="critical" 
              color="indigo" 
            />
          </>
        )}
      </div>

      {/* Main Charts Area */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          {isLoadingOverview ? (
            <ChartSkeleton />
          ) : (
            <Card title="Fleet-wide Request Volume">
              <RequestVolumeChart data={overview?.timeseries?.length > 0 ? overview.timeseries : TIME_SERIES_DATA} />
            </Card>
          )}
        </div>
        
        <div className="space-y-6">
          {isLoadingOverview ? (
            <ChartSkeleton />
          ) : (
            <RecentIncidents alerts={overview?.recent_incidents || []} />
          )}
        </div>
      </div>

      {/* Projects Section */}
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h3 className="text-xl font-bold text-white tracking-tight">Active Projects</h3>
          <div className="flex items-center bg-slate-900/50 p-1 rounded-lg border border-slate-800">
            <button className="p-1.5 rounded-md bg-slate-800 text-white shadow-sm"><LayoutGrid className="w-4 h-4" /></button>
            <button className="p-1.5 rounded-md text-slate-500 hover:text-slate-300 transition-colors"><List className="w-4 h-4" /></button>
          </div>
        </div>

        {isEmpty ? (
          <div className="py-24 flex flex-col items-center justify-center bg-slate-900/30 border-2 border-dashed border-slate-800 rounded-[40px] text-center px-6 animate-in fade-in slide-in-from-bottom-8 duration-1000">
            <div className="w-24 h-24 bg-blue-600/10 rounded-3xl flex items-center justify-center mb-8 border border-blue-500/20 shadow-2xl shadow-blue-500/5">
              <Plus className="w-10 h-10 text-blue-500" />
            </div>
            <h3 className="text-3xl font-black text-white mb-3 tracking-tight">Create your first project</h3>
            <p className="text-slate-400 max-w-md mx-auto mb-10 text-lg font-medium leading-relaxed">
              Welcome to APM.io! Initialize your first project to start monitoring latency, throughput, and system health in real-time.
            </p>
            <button 
              onClick={() => setIsModalOpen(true)}
              className="bg-blue-600 hover:bg-blue-700 text-white px-10 py-4 rounded-2xl font-black text-lg transition-all shadow-2xl shadow-blue-600/30 flex items-center gap-3 active:scale-95"
            >
              <Zap className="w-6 h-6 fill-current" />
              Get Started Now
            </button>
          </div>
        ) : (
          <>
            {(isErrorProjects || isErrorOverview) && (
              <div className="flex items-center gap-3 p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-500">
                <AlertCircle className="w-5 h-5" />
                <p className="text-sm font-bold tracking-tight">Failed to fetch system data. Please check your connection.</p>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {isLoadingProjects ? (
                [...Array(4)].map((_, i) => <ProjectCardSkeleton key={i} />)
              ) : (
                projects?.map((project) => (
                  <ProjectCard key={project.id || project._id} project={{
                    id: project.id || project._id,
                    name: project.name || project.project_name || 'Unnamed Project',
                    status: project.status || 'Healthy',
                    requests: project.requests || '0',
                    latency: project.latency || '0ms',
                    role: project.role
                  }} />
                ))
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
};


export default memo(Dashboard);

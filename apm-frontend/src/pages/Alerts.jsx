import React, { memo } from 'react';
import { useParams } from 'react-router-dom';
import Card from '../components/common/Card';
import { useAlerts, useCreateAlert, useDeleteAlert, useToggleAlert } from '../hooks/useAlerts';
import { useProjects, useProject } from '../hooks/useProjects';
import { Bell, Plus, AlertCircle, Info, Trash2, Clock, Zap, X } from 'lucide-react';

const Alerts = () => {
  const { id: routeProjectId } = useParams();
  const [isModalOpen, setIsModalOpen] = React.useState(false);
  const [formData, setFormData] = React.useState({
    type: 'error_rate',
    threshold: 0.05,
    window: '5m'
  });
  
  const { data: projects } = useProjects();
  const { data: project } = useProject(routeProjectId);
  const projectId = routeProjectId;

  const { data: alerts, isLoading, isError } = useAlerts(projectId);
  const createMutation = useCreateAlert(projectId);
  const deleteMutation = useDeleteAlert(projectId);
  const toggleMutation = useToggleAlert(projectId);

  const isAdmin = project?.role === 'owner' || project?.role === 'admin';

  const handleCreate = (e) => {
    e.preventDefault();
    createMutation.mutate({
      ...formData,
      threshold: formData.type === 'error_rate' ? parseFloat(formData.threshold) : parseInt(formData.threshold),
      enabled: true
    }, {
      onSuccess: () => setIsModalOpen(false)
    });
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-500 relative">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">Alert Configurations</h2>
          <p className="text-slate-400 mt-1 font-medium">Manage notifications for {project?.name || 'Project'}.</p>
        </div>
        {isAdmin && (
          <button 
            onClick={() => setIsModalOpen(true)}
            className="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2.5 rounded-xl font-bold flex items-center gap-2 transition-all shadow-lg shadow-blue-600/20 active:scale-95"
          >
            <Plus className="w-5 h-5" />
            Create Alert
          </button>
        )}
      </div>

      {/* Create Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-[100] flex items-center justify-center p-4">
          <Card className="max-w-md w-full animate-in zoom-in duration-300 relative shadow-2xl">
            <button onClick={() => setIsModalOpen(false)} className="absolute top-4 right-4 text-slate-500 hover:text-white transition-colors">
              <X className="w-5 h-5" />
            </button>
            <h3 className="text-xl font-bold text-white mb-6 tracking-tight flex items-center gap-2">
              <Plus className="w-5 h-5 text-blue-500" />
              Configure New Alert
            </h3>
            
            <form onSubmit={handleCreate} className="space-y-5">
              <div>
                <label className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2">Alert Type</label>
                <select 
                  value={formData.type}
                  onChange={(e) => setFormData({...formData, type: e.target.value, threshold: e.target.value === 'error_rate' ? 0.05 : 500})}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none"
                >
                  <option value="error_rate">Error Rate (%)</option>
                  <option value="latency">High Latency (ms)</option>
                </select>
              </div>

              <div>
                <label className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2">
                  Threshold {formData.type === 'error_rate' ? '(0.01 = 1%)' : '(ms)'}
                </label>
                <input 
                  type="number" 
                  step={formData.type === 'error_rate' ? '0.01' : '1'}
                  value={formData.threshold}
                  onChange={(e) => setFormData({...formData, threshold: e.target.value})}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2">Time Window</label>
                <select 
                  value={formData.window}
                  onChange={(e) => setFormData({...formData, window: e.target.value})}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none"
                >
                  <option value="1m">1 Minute</option>
                  <option value="5m">5 Minutes</option>
                  <option value="15m">15 Minutes</option>
                  <option value="1h">1 Hour</option>
                </select>
              </div>

              <div className="flex gap-3 pt-4">
                <button 
                  type="button" 
                  onClick={() => setIsModalOpen(false)}
                  className="flex-1 px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-sm font-bold transition-all"
                >
                  Cancel
                </button>
                <button 
                  type="submit"
                  disabled={createMutation.isPending}
                  className="flex-1 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm font-bold transition-all disabled:opacity-50"
                >
                  {createMutation.isPending ? 'Creating...' : 'Create Alert'}
                </button>
              </div>
            </form>
          </Card>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4">
        {isLoading ? (
          [...Array(3)].map((_, i) => <div key={i} className="h-24 bg-slate-900/50 rounded-xl animate-pulse border border-slate-800"></div>)
        ) : isError ? (
          <div className="flex items-center gap-3 p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-500">
            <AlertCircle className="w-5 h-5" />
            <p className="text-sm font-bold tracking-tight">Failed to fetch alerts.</p>
          </div>
        ) : (
          alerts?.map((alert) => (
            <Card key={alert.id || alert._id} className="hover:border-slate-700 transition-colors group">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className={`p-3 rounded-xl bg-blue-500/10 text-blue-500`}>
                    <AlertCircle className="w-6 h-6" />
                  </div>
                  <div>
                    <h4 className="text-lg font-bold text-white tracking-tight capitalize">{alert.type.replace('_', ' ')} Alert</h4>
                    <div className="flex items-center gap-3 mt-1">
                      <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest flex items-center gap-1">
                        <Zap className="w-3 h-3" />
                        Threshold: {alert.threshold}{alert.type === 'latency' ? 'ms' : '%'}
                      </span>
                      <span className="text-slate-800">•</span>
                      <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        Window: {alert.window}
                      </span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-6">
                  <div className="text-right">
                    <p className="text-[10px] text-slate-500 font-black uppercase tracking-widest">Status</p>
                    <p className={`text-sm font-bold ${alert.enabled ? 'text-green-400' : 'text-slate-500'}`}>
                      {alert.enabled ? 'Enabled' : 'Disabled'}
                    </p>
                  </div>
                  <div className="flex items-center gap-3">
                    <div 
                      onClick={() => toggleMutation.mutate(alert.id || alert._id)}
                      className={`w-12 h-6 rounded-full relative cursor-pointer border transition-all ${
                        alert.enabled ? 'bg-blue-600/20 border-blue-500/50' : 'bg-slate-800 border-slate-700'
                      }`}
                    >
                      <div className={`absolute top-1 w-4 h-4 rounded-full shadow-lg transition-all ${
                        alert.enabled ? 'right-1 bg-blue-500' : 'left-1 bg-slate-500'
                      }`}></div>
                    </div>
                    <button 
                      onClick={() => deleteMutation.mutate(alert.id || alert._id)}
                      disabled={deleteMutation.isPending}
                      className="p-2 hover:bg-red-500/10 rounded-lg text-slate-500 hover:text-red-500 transition-colors disabled:opacity-50"
                    >
                      <Trash2 className="w-5 h-5" />
                    </button>
                  </div>
                </div>
              </div>
            </Card>
          ))
        )}
        
        {!isLoading && alerts?.length === 0 && (
          <div className="flex flex-col items-center justify-center py-12 border-2 border-dashed border-slate-800 rounded-2xl bg-slate-900/20">
            <Bell className="w-12 h-12 text-slate-700 mb-4" />
            <p className="text-slate-500 font-bold">No alerts configured for this project.</p>
          </div>
        )}
      </div>

      <div className="mt-8">
        <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2 tracking-tight">
          <Bell className="w-5 h-5 text-blue-400" />
          Notification Channels
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {['Slack', 'Email', 'Webhook'].map(channel => (
            <Card key={channel} className="flex flex-col items-center text-center py-8 hover:scale-105 transition-all">
              <div className="w-12 h-12 bg-slate-800 rounded-2xl flex items-center justify-center mb-4 text-slate-400 shadow-inner">
                <Info className="w-6 h-6" />
              </div>
              <h5 className="font-bold text-white tracking-tight">{channel}</h5>
              <p className="text-[11px] text-slate-500 mt-2 mb-6 px-4 font-medium uppercase tracking-wider">Receive real-time alerts via {channel.toLowerCase()}.</p>
              <button className="text-blue-400 hover:text-blue-300 text-sm font-black uppercase tracking-widest">Configure</button>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
};

export default memo(Alerts);

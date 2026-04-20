import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Layout, Search, Bell, Settings as SettingsIcon, Activity, ShieldAlert, Loader2 } from 'lucide-react';
import { useProject } from '../../hooks/useProjects';

const ProjectGuard = ({ children, type = 'monitor' }) => {
  const { id } = useParams();
  const navigate = useNavigate();

  const isValidId = id && 
                    id !== 'undefined' && 
                    id !== 'null' && 
                    id !== ':id' && 
                    id !== 'default';

  const { data: project, isLoading, error } = useProject(isValidId ? id : null);

  if (!isValidId) {
    const config = {
      monitor: {
        icon: Activity,
        title: 'No Project Selected',
        description: 'Please select a project from the dashboard to monitor its performance.'
      },
      logs: {
        icon: Search,
        title: 'Select a Project',
        description: 'Please select a project from the dashboard to view its audit logs.'
      },
      alerts: {
        icon: Bell,
        title: 'Project Required',
        description: 'Please select a project from the dashboard to manage its alerts.'
      },
      settings: {
        icon: SettingsIcon,
        title: 'No Project Selected',
        description: 'Please select a project from the dashboard to manage its settings.'
      },
      activity: {
        icon: Layout,
        title: 'Select a Project',
        description: 'Please select a project from the dashboard to view its activity history.'
      }
    }[type] || { icon: Layout, title: 'Project Required', description: 'Please select a project to continue.' };

    const Icon = config.icon;

    return (
      <div className="flex flex-col items-center justify-center p-20 text-center animate-in fade-in zoom-in duration-500">
        <div className="w-20 h-20 bg-slate-900 rounded-3xl flex items-center justify-center mb-6 border border-slate-800 shadow-2xl">
          <Icon className="w-10 h-10 text-slate-500" />
        </div>
        <h2 className="text-2xl font-black text-white mb-2 tracking-tight">{config.title}</h2>
        <p className="text-slate-400 max-w-sm mx-auto font-medium">{config.description}</p>
        <button
          onClick={() => navigate('/dashboard')}
          className="mt-8 px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-2xl font-black transition-all shadow-xl shadow-blue-600/20 active:scale-95"
        >
          Go to Dashboard
        </button>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center p-40">
        <Loader2 className="w-12 h-12 text-blue-500 animate-spin" />
        <p className="text-slate-500 mt-4 font-bold uppercase tracking-widest text-xs">Verifying Permissions...</p>
      </div>
    );
  }

  if (error) {
    const isForbidden = error.response?.status === 403;

    return (
      <div className="flex flex-col items-center justify-center p-20 text-center animate-in fade-in zoom-in duration-500">
        <div className="w-20 h-20 bg-red-500/10 rounded-3xl flex items-center justify-center mb-6 border border-red-500/20 shadow-2xl shadow-red-500/10">
          <ShieldAlert className="w-10 h-10 text-red-500" />
        </div>
        <h2 className="text-2xl font-black text-white mb-2 tracking-tight">
          {isForbidden ? 'Access Denied' : 'Project Not Found'}
        </h2>
        <p className="text-slate-400 max-w-sm mx-auto font-medium">
          {isForbidden
            ? "You don't have permission to access this project. Please contact the project owner."
            : "The project you are looking for doesn't exist or has been deleted."}
        </p>
        <button
          onClick={() => navigate('/dashboard')}
          className="mt-8 px-8 py-3 bg-slate-800 hover:bg-slate-700 text-white rounded-2xl font-black transition-all shadow-xl active:scale-95"
        >
          Return to Dashboard
        </button>
      </div>
    );
  }

  return children;
};

export default ProjectGuard;

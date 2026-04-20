import React, { memo } from 'react';
import { NavLink, useParams } from 'react-router-dom';
import {
  LayoutDashboard,
  Activity,
  FileText,
  Bell,
  Settings,
  Zap,
  History
} from 'lucide-react';
import { useProjectStore } from '../../store/useProjectStore';

const Sidebar = () => {
  const { id } = useParams();
  const { selectedProjectId } = useProjectStore();

  // Use URL id if available, otherwise fallback to global state
  const activeProjectId = id || selectedProjectId;
  const hasValidProject = activeProjectId && activeProjectId !== 'null' && activeProjectId !== 'undefined';

  const navItems = [
    { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
    { 
      name: 'Project Monitor', 
      path: hasValidProject ? `/projects/${activeProjectId}` : '/dashboard', 
      icon: Activity 
    },
    { 
      name: 'Logs', 
      path: hasValidProject ? `/projects/${activeProjectId}/logs` : '/dashboard', 
      icon: FileText 
    },
    { 
      name: 'Alerts', 
      path: hasValidProject ? `/projects/${activeProjectId}/alerts` : '/dashboard', 
      icon: Bell 
    },
    { 
      name: 'Settings', 
      path: hasValidProject ? `/projects/${activeProjectId}/settings` : '/dashboard', 
      icon: Settings 
    },
    { 
      name: 'Activity', 
      path: hasValidProject ? `/projects/${activeProjectId}/activity` : '/dashboard', 
      icon: History 
    },
  ];

  return (
    <aside className="fixed left-0 top-0 h-screen w-64 bg-slate-900 border-r border-slate-800 flex flex-col z-50 shadow-2xl">
      <div className="p-8 flex items-center gap-3 group/logo cursor-pointer">
        <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center shadow-lg shadow-blue-600/30 group-hover/logo:scale-110 group-hover/logo:rotate-3 transition-all duration-300">
          <Zap className="text-white w-6 h-6 fill-current" />
        </div>
        <h1 className="text-xl font-black tracking-tighter text-white group-hover/logo:text-blue-400 transition-colors">
          APM<span className="text-blue-500">.</span>io
        </h1>
      </div>

      <nav className="flex-1 px-4 py-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.name + item.path}
            to={item.path}
            className={({ isActive }) => `
              group flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-300 relative overflow-hidden
              ${isActive
                ? 'bg-blue-600/10 text-blue-400 font-bold border-l-2 border-blue-500 shadow-[inset_0_0_15px_rgba(37,99,235,0.05)]'
                : 'text-slate-400 hover:bg-slate-800/80 hover:text-slate-200 font-medium'}
            `}
          >
            {({ isActive }) => (
              <>
                <item.icon className={`w-5 h-5 transition-colors ${isActive ? 'text-blue-400' : 'group-hover:text-slate-200'}`} />
                <span className="relative z-10">{item.name}</span>
              </>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-slate-800">
        <div className="bg-slate-800/50 rounded-xl p-4">
          <p className="text-xs text-slate-500 uppercase font-bold tracking-wider mb-2">Plan</p>
          <p className="text-sm text-slate-200 font-medium">Professional Plan</p>
          <div className="mt-3 w-full bg-slate-700 h-1.5 rounded-full overflow-hidden">
            <div className="bg-indigo-500 h-full w-2/3"></div>
          </div>
          <p className="text-[10px] text-slate-400 mt-2">65% of monthly quota used</p>
        </div>
      </div>
    </aside>
  );
};

export default memo(Sidebar);

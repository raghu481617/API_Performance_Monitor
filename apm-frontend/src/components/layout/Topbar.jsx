import React, { memo, useState, useRef, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Search, ChevronDown, Clock, Circle, LogOut, User } from 'lucide-react';
import { useProjects } from '../../hooks/useProjects';
import { useProjectStore } from '../../store/useProjectStore';
import { useAuthStore } from '../../store/authStore';
import { useSystemStatus } from '../../hooks/useSystemStatus';

const Topbar = () => {
  const { data: health } = useSystemStatus();
  const { id } = useParams();
  const navigate = useNavigate();
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const dropdownRef = useRef(null);
  
  const { data: projects, isLoading } = useProjects();
  const { setSelectedProjectId } = useProjectStore();
  const { user, logout } = useAuthStore();


  // Close dropdown on click outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const currentProject = projects?.find(p => (p.id || p._id) === id) || projects?.[0];

  const handleProjectChange = (projectId) => {
    setSelectedProjectId(projectId);
    setIsDropdownOpen(false);
    navigate(`/projects/${projectId}`);
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <header className="h-20 border-b border-slate-800 bg-slate-900/80 backdrop-blur-xl flex items-center justify-between px-8 sticky top-0 z-40 shadow-sm">
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-2 text-sm">
          <span className="font-bold text-slate-500 uppercase tracking-widest text-[10px]">Project</span>
          <div className="relative" ref={dropdownRef}>
            <div 
              onClick={() => setIsDropdownOpen(!isDropdownOpen)}
              className={`flex items-center gap-2 bg-slate-800/50 px-4 py-2 rounded-xl border transition-all cursor-pointer hover:bg-slate-700/50 ${isDropdownOpen ? 'border-blue-500 bg-slate-700' : 'border-slate-700'}`}
            >
              <span className="font-bold text-slate-200">
                {isLoading ? 'Loading...' : currentProject?.name || 'Select Project'}
              </span>
              <ChevronDown className={`w-4 h-4 text-slate-500 transition-transform duration-200 ${isDropdownOpen ? 'rotate-180 text-blue-400' : ''}`} />
            </div>
            
            {isDropdownOpen && (
              <div className="absolute top-full left-0 mt-2 w-64 bg-slate-900 border border-slate-800 rounded-xl shadow-2xl py-2 z-50 animate-in fade-in slide-in-from-top-2 duration-200">
                {!projects || projects.length === 0 ? (
                  <div className="px-4 py-3 text-center">
                    <p className="text-xs text-slate-500 font-bold uppercase tracking-wider mb-2">No projects found</p>
                    <button 
                      onClick={() => navigate('/dashboard')}
                      className="text-[10px] text-blue-500 font-black uppercase tracking-widest hover:underline"
                    >
                      Create Project
                    </button>
                  </div>
                ) : (
                  projects.map(project => (
                    <div 
                      key={project.id || project._id}
                      onClick={() => handleProjectChange(project.id || project._id)}
                      className="px-4 py-2.5 hover:bg-slate-800 cursor-pointer flex items-center justify-between group/item transition-colors"
                    >
                      <span className={`text-sm font-medium ${id === (project.id || project._id) ? 'text-blue-400' : 'text-slate-300 group-hover/item:text-white'}`}>
                        {project.name}
                      </span>
                      {id === (project.id || project._id) && <Circle className="w-1.5 h-1.5 fill-blue-500 text-blue-500" />}
                    </div>
                  ))
                )}
              </div>
            )}
          </div>
        </div>
        
        <div className="flex items-center gap-2 text-sm">
          <div className="group relative">
            <div className={`flex items-center gap-2 px-3 py-1.5 rounded-lg border transition-all duration-500 shadow-inner cursor-help ${
              health?.status === 'healthy' 
                ? 'bg-green-500/10 text-green-400 border-green-500/20' 
                : 'bg-amber-500/10 text-amber-500 border-amber-500/20'
            }`}>
              <Circle className={`w-2 h-2 fill-current ${health?.status === 'healthy' ? 'animate-pulse' : ''}`} />
              <span className="font-bold text-[10px] uppercase tracking-wider">
                {health?.status === 'healthy' ? 'System Healthy' : 'System Degraded'}
              </span>
            </div>
            
            {/* Health Details Tooltip */}
            <div className="absolute top-full left-0 mt-2 w-48 bg-slate-900 border border-slate-800 rounded-xl shadow-2xl p-4 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all z-50">
              <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-3">Service Health</p>
              <div className="space-y-2">
                {health?.services && Object.entries(health.services).map(([service, status]) => (
                  <div key={service} className="flex items-center justify-between">
                    <span className="text-xs text-slate-400 capitalize">{service}</span>
                    <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${
                      status === 'healthy' ? 'bg-green-500/10 text-green-500' : 'bg-red-500/10 text-red-500'
                    }`}>
                      {status}
                    </span>
                  </div>
                ))}
                {!health && <p className="text-xs text-slate-600 italic">Fetching status...</p>}
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="flex items-center gap-6">
        <div className="relative group">
          <Search className="w-4 h-4 text-slate-500 absolute left-4 top-1/2 -translate-y-1/2 group-focus-within:text-blue-500 transition-colors" />
          <input 
            type="text" 
            placeholder="Search logs, traces..." 
            className="bg-slate-800/50 border border-slate-700/50 rounded-xl py-2.5 pl-11 pr-4 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30 w-72 transition-all placeholder:text-slate-600 font-medium"
          />
        </div>
        
        <div className="h-8 w-px bg-slate-800/50"></div>
        
        {/* User Profile & Logout */}
        <div className="relative group">
          <div className="flex items-center gap-3 bg-slate-800/50 hover:bg-slate-800 pl-3 pr-2 py-1.5 rounded-xl border border-slate-700 cursor-pointer transition-all">
            <div className="w-7 h-7 bg-blue-600 rounded-lg flex items-center justify-center text-[10px] font-black text-white">
              {user?.name?.substring(0, 2).toUpperCase() || <User className="w-4 h-4" />}
            </div>
            <div className="text-left hidden md:block">
              <p className="text-xs font-bold text-white leading-none">{user?.name || 'User'}</p>
              <p className="text-[10px] text-slate-500 font-medium leading-none mt-1">Admin</p>
            </div>
            <ChevronDown className="w-3.5 h-3.5 text-slate-500 ml-1" />
          </div>

          {/* Dropdown */}
          <div className="absolute top-full right-0 mt-2 w-48 bg-slate-900 border border-slate-800 rounded-xl shadow-2xl py-2 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all z-50">
            <div className="px-4 py-2 border-b border-slate-800 mb-2">
              <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Account</p>
              <p className="text-xs text-slate-300 mt-1 truncate">{user?.email}</p>
            </div>
            <div 
              onClick={handleLogout}
              className="px-4 py-2.5 hover:bg-red-500/10 cursor-pointer flex items-center gap-3 group/logout"
            >
              <LogOut className="w-4 h-4 text-slate-500 group-hover/logout:text-red-500 transition-colors" />
              <span className="text-sm font-medium text-slate-300 group-hover/logout:text-red-500 transition-colors">Sign Out</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default memo(Topbar);

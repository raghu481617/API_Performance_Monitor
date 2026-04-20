import React from 'react';
import { Link } from 'react-router-dom';
import Card from './Card';
import StatusBadge from './StatusBadge';
import { ArrowUpRight, Activity, Clock } from 'lucide-react';

const ProjectCard = ({ project }) => {
  return (
    <Link to={`/projects/${project.id}`} className="group block">
      <Card className="hover:scale-105 hover:border-blue-500/50 hover:shadow-2xl hover:shadow-blue-500/10 transition-all cursor-pointer h-full relative overflow-hidden duration-300">
        <div className="flex justify-between items-start mb-6 relative z-10">
          <div className="flex gap-2">
            <StatusBadge status={project.status} />
            {project.role && (
              <span className={`px-2 py-1 rounded-md text-[8px] font-black uppercase tracking-tighter border ${
                project.role === 'owner' ? 'bg-amber-500/10 text-amber-500 border-amber-500/20' : 
                project.role === 'admin' ? 'bg-blue-500/10 text-blue-400 border-blue-500/20' : 
                'bg-slate-500/10 text-slate-400 border-slate-500/20'
              }`}>
                {project.role}
              </span>
            )}
          </div>
          <div className="p-2 bg-slate-800/50 rounded-xl group-hover:bg-blue-600 group-hover:text-white transition-all duration-300 group-hover:rotate-12">
            <ArrowUpRight className="w-4 h-4 text-slate-500 group-hover:text-white transition-colors" />
          </div>
        </div>
        
        <h3 className="text-xl font-black text-white mb-2 group-hover:text-blue-400 transition-colors relative z-10 tracking-tight">{project.name}</h3>
        
        <div className="grid grid-cols-2 gap-4 border-t border-slate-800/50 pt-6 mt-4 relative z-10">
          <div className="flex flex-col gap-1">
            <div className="flex items-center gap-1.5">
              <Activity className="w-3 h-3 text-slate-500 group-hover:text-blue-400 transition-colors" />
              <p className="text-[10px] text-slate-500 font-black uppercase tracking-widest group-hover:text-slate-400 transition-colors">Requests</p>
            </div>
            <p className="text-lg font-bold text-slate-100 group-hover:text-white transition-colors">{project.requests}</p>
          </div>
          <div className="flex flex-col gap-1">
            <div className="flex items-center gap-1.5">
              <Clock className="w-3 h-3 text-slate-500 group-hover:text-amber-400 transition-colors" />
              <p className="text-[10px] text-slate-500 font-black uppercase tracking-widest group-hover:text-slate-400 transition-colors">Latency</p>
            </div>
            <p className="text-lg font-bold text-slate-100 group-hover:text-white transition-colors">{project.latency}</p>
          </div>
        </div>

        {/* Subtle background gradient on hover */}
        <div className="absolute inset-0 bg-gradient-to-br from-blue-600/0 to-blue-600/0 group-hover:from-blue-600/5 group-hover:to-transparent transition-all duration-500"></div>
      </Card>
    </Link>
  );
};

export default ProjectCard;

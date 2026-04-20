import React, { useState } from 'react';
import { X, Zap, Loader2, Plus } from 'lucide-react';
import { useCreateProject } from '../../hooks/useProjects';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';

const CreateProjectModal = ({ isOpen, onClose }) => {
  const [name, setName] = useState('');
  const createMutation = useCreateProject();
  const navigate = useNavigate();

  if (!isOpen) return null;

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!name.trim()) return;

    createMutation.mutate({ name }, {
      onSuccess: (data) => {
        toast.success('Project created successfully!');
        setName('');
        onClose();
        // Auto-select and navigate to the new project
        const projectId = data.id || data._id;
        navigate(`/projects/${projectId}`);
      },
      onError: (err) => {
        toast.error(err.response?.data?.detail || 'Failed to create project');
      }
    });
  };

  return (
    <div className="fixed inset-0 z-[60] flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-in fade-in duration-300">
      <div className="bg-slate-900 border border-slate-800 rounded-3xl w-full max-w-md overflow-hidden shadow-2xl shadow-blue-500/10 animate-in zoom-in-95 duration-300">
        <div className="p-6 border-b border-slate-800 flex justify-between items-center bg-slate-900/50">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center shadow-lg shadow-blue-600/30">
              <Zap className="text-white w-6 h-6 fill-current" />
            </div>
            <h3 className="text-xl font-black text-white tracking-tight">New Project</h3>
          </div>
          <button onClick={onClose} className="p-2 hover:bg-slate-800 rounded-xl text-slate-500 hover:text-white transition-colors">
            <X className="w-6 h-6" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-8 space-y-6">
          <div className="space-y-2">
            <label className="text-xs font-black text-slate-500 uppercase tracking-widest ml-1">Project Name</label>
            <input 
              autoFocus
              type="text" 
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. Production Backend"
              className="w-full bg-slate-950 border border-slate-800 rounded-2xl px-5 py-4 text-white focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 transition-all placeholder:text-slate-700 font-medium"
            />
          </div>

          <p className="text-xs text-slate-500 leading-relaxed px-1">
            Once created, you'll receive a unique API key to start monitoring your application latency and logs.
          </p>

          <button 
            type="submit"
            disabled={createMutation.isPending || !name.trim()}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:hover:bg-blue-600 text-white py-4 rounded-2xl font-black transition-all shadow-xl shadow-blue-600/20 flex items-center justify-center gap-2 active:scale-95"
          >
            {createMutation.isPending ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Plus className="w-5 h-5" />
            )}
            {createMutation.isPending ? 'Creating Project...' : 'Initialize Project'}
          </button>
        </form>
      </div>
    </div>
  );
};

export default CreateProjectModal;

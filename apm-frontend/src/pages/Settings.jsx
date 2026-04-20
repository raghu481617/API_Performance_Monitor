import React, { memo, useState } from 'react';
import { toast } from 'react-hot-toast';
import { useParams } from 'react-router-dom';
import Card from '../components/common/Card';
import { 
  Key, 
  MessageSquare, 
  RotateCw, 
  Copy, 
  Save, 
  ShieldCheck, 
  AlertCircle, 
  Users, 
  UserPlus, 
  UserMinus, 
  Shield, 
  ShieldAlert 
} from 'lucide-react';
import { useProject, useUpdateProject, useRotateKey, useDeleteProject } from '../hooks/useProjects';
import { useProjectMembers, useRemoveMember, useUpdateMemberRole } from '../hooks/useMembers';
import { useProjectInvites, useSendInvite, useRevokeInvite } from '../hooks/useInvites';

const Settings = () => {
  const { id } = useParams();
  const [rotatedKey, setRotatedKey] = useState(null);
  
  const { data: project, isLoading: isLoadingProject, error: projectError, isError } = useProject(id);
  const { data: members, isLoading: isLoadingMembers } = useProjectMembers(id);
  const { data: pendingInvites, isLoading: isLoadingInvites } = useProjectInvites(id);
  
  const updateMutation = useUpdateProject();
  const rotateMutation = useRotateKey();
  const deleteMutation = useDeleteProject();
  const sendInviteMutation = useSendInvite(id);
  const removeMemberMutation = useRemoveMember(id);
  const updateRoleMutation = useUpdateMemberRole(id);
  const revokeInviteMutation = useRevokeInvite(id);

  const [newMemberEmail, setNewMemberEmail] = useState('');
  const [newMemberRole, setNewMemberRole] = useState('member');

  const isAdmin = project?.role === 'owner' || project?.role === 'admin';
  const isOwner = project?.role === 'owner';

  const handleUpdateWebhook = (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const slack_webhook_url = formData.get('slack_webhook_url');
    updateMutation.mutate({ id, data: { ...project, slack_webhook_url } });
  };

  const handleAddMember = (e) => {
    e.preventDefault();
    if (!newMemberEmail) return;
    sendInviteMutation.mutate({ email: newMemberEmail, role: newMemberRole }, {
      onSuccess: () => {
        setNewMemberEmail('');
      }
    });
  };

  if (isLoadingProject) {
    return (
      <div className="animate-pulse space-y-8">
        <div className="h-20 bg-slate-900 rounded-xl"></div>
        <div className="h-64 bg-slate-900 rounded-xl"></div>
      </div>
    );
  }

  if (isError) {
    const status = projectError?.response?.status;
    const message = status === 403 
      ? "You do not have permission to view this project's settings." 
      : status === 404 
        ? "The requested project was not found." 
        : "Failed to load project settings. Please try again later.";

    return (
      <div className="flex flex-col items-center justify-center p-20 text-center">
        <ShieldAlert className="w-12 h-12 text-red-500 mb-4" />
        <h2 className="text-xl font-bold text-white mb-2">Access Denied</h2>
        <p className="text-slate-400 mb-6">{message}</p>
        <button 
          onClick={() => window.location.href = '/dashboard'}
          className="px-6 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-lg font-bold transition-all"
        >
          Return to Dashboard
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-4xl space-y-8 animate-in fade-in duration-500 pb-20">
      <div className="flex justify-between items-start">
        <div>
          <h2 className="text-2xl font-bold text-white">Project Settings</h2>
          <p className="text-slate-400 mt-1">Configure your project authentication and integrations for {project?.name}.</p>
        </div>
        {!isAdmin && (
          <div className="bg-amber-500/10 text-amber-500 px-4 py-2 rounded-xl border border-amber-500/20 flex items-center gap-2 text-xs font-bold uppercase tracking-wider">
            <ShieldAlert className="w-4 h-4" />
            Read Only Access
          </div>
        )}
      </div>


      {/* Team Management Section */}
      <section className="space-y-6">
        <h3 className="text-lg font-bold text-white flex items-center gap-2">
          <Users className="w-5 h-5 text-blue-400" />
          Team Members
        </h3>
        <Card>
          <div className="space-y-6">
            {isAdmin && (
              <form onSubmit={handleAddMember} className="flex gap-3 pb-6 border-b border-slate-800/50">
                <input 
                  type="email" 
                  value={newMemberEmail}
                  onChange={(e) => setNewMemberEmail(e.target.value)}
                  placeholder="Collaborator's email..."
                  className="flex-1 bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
                />
                <select 
                  value={newMemberRole}
                  onChange={(e) => setNewMemberRole(e.target.value)}
                  className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-300 focus:outline-none"
                >
                  <option value="member">Member</option>
                  <option value="admin">Admin</option>
                </select>
                <button 
                  type="submit"
                  disabled={sendInviteMutation.isPending}
                  className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm font-bold transition-all disabled:opacity-50 flex items-center gap-2"
                >
                  <UserPlus className="w-4 h-4" />
                  Invite
                </button>
              </form>
            )}

            <div className="space-y-4">
               {members?.map(member => (
                <div key={member.user_id} className="flex items-center justify-between group/member p-2 rounded-xl hover:bg-slate-800/30 transition-all">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 bg-slate-800 rounded-lg flex items-center justify-center text-[10px] font-black text-slate-400">
                      {member.email?.substring(0, 2).toUpperCase()}
                    </div>
                    <div>
                      <p className="text-sm font-bold text-slate-200">{member.email}</p>
                      <p className="text-[10px] text-slate-500 font-medium uppercase tracking-widest flex items-center gap-1">
                        {member.role === 'owner' ? <Shield className="w-3 h-3 text-amber-500" /> : <Shield className="w-3 h-3" />}
                        {member.role}
                      </p>
                    </div>
                  </div>
                  
                  {isAdmin && member.role !== 'owner' && (
                    <div className="flex items-center gap-2 opacity-0 group-hover/member:opacity-100 transition-opacity">
                      <select 
                        value={member.role}
                        onChange={(e) => updateRoleMutation.mutate({ userId: member.user_id, role: e.target.value })}
                        className="bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-[10px] text-slate-300 focus:outline-none"
                      >
                        <option value="member">Member</option>
                        <option value="admin">Admin</option>
                      </select>
                      <button 
                        onClick={() => removeMemberMutation.mutate(member.user_id)}
                        className="p-1.5 hover:bg-red-500/10 text-slate-500 hover:text-red-500 rounded-lg transition-all"
                      >
                        <UserMinus className="w-4 h-4" />
                      </button>
                    </div>
                  )}
                </div>
              ))}

              {/* Pending Invites */}
              {pendingInvites?.length > 0 && (
                <div className="mt-8 pt-6 border-t border-slate-800/50">
                   <h4 className="text-xs font-black text-slate-500 uppercase tracking-widest mb-4">Pending Invitations</h4>
                   <div className="space-y-4">
                     {pendingInvites.map(invite => (
                       <div key={invite.id} className="flex items-center justify-between group/invite p-2 rounded-xl hover:bg-slate-800/30 transition-all">
                         <div className="flex items-center gap-3">
                           <div className="w-8 h-8 bg-blue-500/10 rounded-lg flex items-center justify-center text-[10px] font-black text-blue-500 border border-blue-500/20">
                             ?
                           </div>
                           <div>
                             <p className="text-sm font-bold text-slate-200">{invite.email}</p>
                             <p className="text-[10px] text-blue-500 font-medium uppercase tracking-widest">{invite.role} (Pending)</p>
                           </div>
                         </div>
                         {isAdmin && (
                           <button 
                             onClick={() => revokeInviteMutation.mutate(invite.id)}
                             className="p-1.5 hover:bg-red-500/10 text-slate-500 hover:text-red-500 rounded-lg opacity-0 group-hover/invite:opacity-100 transition-all"
                           >
                             <UserMinus className="w-4 h-4" />
                           </button>
                         )}
                       </div>
                     ))}
                   </div>
                </div>
              )}
            </div>
          </div>
        </Card>
      </section>

      <section className="space-y-6">
        <h3 className="text-lg font-bold text-white flex items-center gap-2">
          <Key className="w-5 h-5 text-amber-400" />
          API Authentication
        </h3>
        <Card>
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-bold text-slate-500 uppercase mb-2">Project API Key</label>
              <div className="flex gap-3">
                <div className="flex-1 bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 font-mono text-sm text-slate-300 flex items-center justify-between gap-4 overflow-hidden">
                  <span className="truncate select-all">
                    {rotatedKey 
                      ? rotatedKey 
                      : '••••••••••••••••••••••••••••••••'}
                  </span>
                  <div className="flex items-center gap-3">
                    {rotatedKey && (
                      <button 
                        onClick={() => {
                          navigator.clipboard.writeText(rotatedKey);
                          toast.success('New API Key copied!');
                        }}
                        className="p-1 hover:bg-slate-800 rounded transition-colors text-blue-400 hover:text-blue-300"
                        title="Copy New Key"
                      >
                        <Copy className="w-4 h-4" />
                      </button>
                    )}
                    {!rotatedKey && (
                      <div className="text-[10px] bg-slate-800 px-2 py-0.5 rounded text-slate-500 font-black uppercase tracking-tighter">
                        Masked
                      </div>
                    )}
                  </div>
                </div>
                <button 
                  onClick={() => {
                    rotateMutation.mutate(id, {
                      onSuccess: (data) => {
                        setRotatedKey(data.api_key);
                        toast.success('API Key rotated successfully!');
                      }
                    });
                  }}
                  disabled={!isAdmin || rotateMutation.isPending}
                  className="flex items-center gap-2 px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-sm font-semibold text-slate-300 hover:bg-slate-700 transition-colors disabled:opacity-50"
                >
                  <RotateCw className={`w-4 h-4 ${rotateMutation.isPending ? 'animate-spin' : ''}`} />
                  Rotate Key
                </button>
              </div>
              <p className="text-xs text-slate-500 mt-3 flex items-center gap-2">
                <ShieldCheck className="w-3.5 h-3.5 text-blue-500" />
                {rotatedKey 
                  ? "Copy your new key now. For security, it won't be shown again after you refresh." 
                  : "API keys are only shown once upon creation or rotation. Rotate the key if you lost it."}
              </p>
            </div>
          </div>
        </Card>
      </section>

      <section className="space-y-6">
        <h3 className="text-lg font-bold text-white flex items-center gap-2">
          <MessageSquare className="w-5 h-5 text-indigo-400" />
          Integrations
        </h3>
        <Card>
          <form onSubmit={handleUpdateWebhook} className="space-y-6">
            <div>
              <label className="block text-sm font-bold text-slate-500 uppercase mb-2">Slack Webhook URL</label>
              <input 
                type="text" 
                name="slack_webhook_url"
                defaultValue={project?.slack_webhook_url || ''}
                readOnly={!isAdmin}
                placeholder="https://hooks.slack.com/services/..."
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 disabled:bg-slate-950 disabled:text-slate-500"
              />
              <div className="mt-4 flex justify-end">
                <button 
                  type="submit"
                  disabled={!isAdmin || updateMutation.isPending}
                  className="flex items-center gap-2 px-6 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-bold transition-all shadow-lg shadow-indigo-600/20 disabled:opacity-50"
                >
                  <Save className="w-4 h-4" />
                  {updateMutation.isPending ? 'Saving...' : 'Save Changes'}
                </button>
              </div>
            </div>
          </form>
        </Card>
      </section>

      {isOwner && (
        <section className="space-y-6">
          <h3 className="text-lg font-bold text-red-500 flex items-center gap-2">
            Danger Zone
          </h3>
          <Card className="border-red-500/20 bg-red-500/5">
            <div className="flex justify-between items-center">
              <div>
                <p className="text-sm font-bold text-slate-200">Delete this project</p>
                <p className="text-xs text-slate-500 mt-1">Once you delete a project, there is no going back. Please be certain.</p>
              </div>
              <button 
                onClick={() => {
                  if(window.confirm('Are you sure you want to delete this project?')) {
                    deleteMutation.mutate(id);
                  }
                }}
                disabled={deleteMutation.isPending}
                className="px-4 py-2 bg-red-600/10 hover:bg-red-600/20 text-red-500 border border-red-500/20 rounded-lg text-sm font-bold transition-all disabled:opacity-50"
              >
                {deleteMutation.isPending ? 'Deleting...' : 'Delete Project'}
              </button>
            </div>
          </Card>
        </section>
      )}
    </div>
  );
};

export default memo(Settings);

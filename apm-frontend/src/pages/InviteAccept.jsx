import React, { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Zap, Loader2, CheckCircle2, XCircle, ArrowRight } from 'lucide-react';
import { useInviteDetails, useAcceptInvite } from '../hooks/useInvites';
import { useAuthStore } from '../store/authStore';
import Card from '../components/common/Card';

const InviteAccept = () => {
  const { token } = useParams();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuthStore();
  const { data: invite, isLoading, isError } = useInviteDetails(token);
  const acceptMutation = useAcceptInvite();

  const handleAccept = () => {
    acceptMutation.mutate(token, {
      onSuccess: (data) => {
        navigate(`/projects/${data.project_id}`);
      }
    });
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center">
        <Loader2 className="w-12 h-12 text-blue-500 animate-spin" />
      </div>
    );
  }

  if (isError) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center p-6">
        <Card className="max-w-md w-full text-center p-12">
          <XCircle className="w-16 h-16 text-red-500 mx-auto mb-6" />
          <h2 className="text-2xl font-bold text-white mb-2">Invalid Invitation</h2>
          <p className="text-slate-400 mb-8">This invitation link is invalid, expired, or has already been used.</p>
          <button 
            onClick={() => navigate('/dashboard')}
            className="w-full py-3 bg-slate-800 hover:bg-slate-700 text-white rounded-xl font-bold transition-all"
          >
            Go to Dashboard
          </button>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 flex items-center justify-center p-6 bg-[radial-gradient(circle_at_center,_var(--tw-gradient-stops))] from-blue-900/10 via-slate-950 to-slate-950">
      <div className="w-full max-w-md animate-in fade-in zoom-in duration-500">
        <div className="text-center mb-10">
          <div className="inline-flex w-16 h-16 bg-blue-600 rounded-2xl items-center justify-center shadow-2xl shadow-blue-600/30 mb-6">
            <Zap className="text-white w-10 h-10 fill-current" />
          </div>
          <h1 className="text-3xl font-black text-white tracking-tighter">You've been invited!</h1>
          <p className="text-slate-400 mt-2 font-medium">Join the team for <span className="text-white font-bold">{invite.project_name}</span></p>
        </div>

        <Card className="p-8 text-center">
          <div className="mb-8">
            <p className="text-slate-400 text-sm mb-1">Invitation for</p>
            <p className="text-white font-bold text-lg">{invite.email}</p>
            <div className="mt-4 inline-flex px-3 py-1 bg-blue-500/10 border border-blue-500/20 rounded-full text-blue-500 text-xs font-bold uppercase tracking-widest">
              Role: {invite.role}
            </div>
          </div>

          {!isAuthenticated ? (
            <div className="space-y-4">
              <p className="text-amber-500 text-xs font-bold flex items-center justify-center gap-2 mb-4 bg-amber-500/10 py-3 rounded-lg border border-amber-500/20">
                Please login or register to accept this invitation.
              </p>
              <button 
                onClick={() => navigate('/login', { state: { from: window.location.pathname } })}
                className="w-full py-4 bg-blue-600 hover:bg-blue-700 text-white rounded-2xl font-black shadow-xl shadow-blue-600/20 flex items-center justify-center gap-2 group"
              >
                Sign In to Accept
                <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </button>
            </div>
          ) : (
            <button 
              onClick={handleAccept}
              disabled={acceptMutation.isPending}
              className="w-full py-4 bg-green-600 hover:bg-green-700 text-white rounded-2xl font-black shadow-xl shadow-green-600/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50"
            >
              {acceptMutation.isPending ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <>
                  <CheckCircle2 className="w-5 h-5" />
                  Accept Invitation
                </>
              )}
            </button>
          )}

          <button 
            onClick={() => navigate('/dashboard')}
            className="mt-6 text-slate-500 hover:text-slate-300 text-sm font-bold transition-colors"
          >
            Decline Invitation
          </button>
        </Card>
      </div>
    </div>
  );
};

export default InviteAccept;

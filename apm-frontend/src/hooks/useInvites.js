import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  inviteMember, getProjectInvites, getInviteDetails, 
  acceptInvite, revokeInvite 
} from '../api/invites.api';
import { toast } from 'react-hot-toast';

export const useProjectInvites = (projectId) => {
  return useQuery({
    queryKey: ['invites', projectId],
    queryFn: () => getProjectInvites(projectId),
    enabled: !!projectId
  });
};

export const useInviteDetails = (token) => {
  return useQuery({
    queryKey: ['invite', token],
    queryFn: () => getInviteDetails(token),
    enabled: !!token,
    retry: false
  });
};

export const useSendInvite = (projectId) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ email, role }) => inviteMember(projectId, email, role),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['invites', projectId] });
      toast.success('Invitation sent successfully');
    },
    onError: (error) => {
      toast.error(error.response?.data?.detail || 'Failed to send invitation');
    }
  });
};

export const useAcceptInvite = () => {
  return useMutation({
    mutationFn: (token) => acceptInvite(token),
    onSuccess: () => {
      toast.success('Invitation accepted!');
    },
    onError: (error) => {
      toast.error(error.response?.data?.detail || 'Failed to accept invitation');
    }
  });
};

export const useRevokeInvite = (projectId) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (inviteId) => revokeInvite(inviteId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['invites', projectId] });
      toast.success('Invitation revoked');
    }
  });
};

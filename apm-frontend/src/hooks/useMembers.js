import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  getProjectMembers, 
  addProjectMember, 
  removeProjectMember, 
  updateMemberRole 
} from '../api/projects.api';

export const useProjectMembers = (projectId) => {
  return useQuery({
    queryKey: ['project_members', projectId],
    queryFn: () => getProjectMembers(projectId),
    enabled: !!projectId,
  });
};

export const useAddMember = (projectId) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ email, role }) => addProjectMember(projectId, email, role),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['project_members', projectId] });
      queryClient.invalidateQueries({ queryKey: ['project', projectId] });
    },
  });
};

export const useRemoveMember = (projectId) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (userId) => removeProjectMember(projectId, userId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['project_members', projectId] });
      queryClient.invalidateQueries({ queryKey: ['project', projectId] });
    },
  });
};

export const useUpdateMemberRole = (projectId) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ userId, role }) => updateMemberRole(projectId, userId, role),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['project_members', projectId] });
    },
  });
};

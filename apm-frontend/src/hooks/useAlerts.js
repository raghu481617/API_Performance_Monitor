import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getAlerts, createAlert, deleteAlert, toggleAlertStatus } from '../api/alerts.api';

export const useAlerts = (projectId) => {
  return useQuery({
    queryKey: ['alerts', projectId],
    queryFn: () => getAlerts(projectId),
    enabled: !!projectId,
  });
};

export const useCreateAlert = (projectId) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (alertData) => createAlert(projectId, alertData),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['alerts', projectId] });
    },
  });
};

export const useDeleteAlert = (projectId) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (alertId) => deleteAlert(projectId, alertId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['alerts', projectId] });
    },
  });
};

export const useToggleAlert = (projectId) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (alertId) => toggleAlertStatus(projectId, alertId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['alerts', projectId] });
    },
  });
};

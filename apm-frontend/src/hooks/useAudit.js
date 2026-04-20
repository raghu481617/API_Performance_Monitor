import { useQuery } from '@tanstack/react-query';
import { getProjectAuditLogs, getUserAuditLogs } from '../api/audit.api';

export const useProjectAudit = (projectId, params = {}) => {
  return useQuery({
    queryKey: ['audit-logs', projectId, params],
    queryFn: () => getProjectAuditLogs(projectId, params),
    enabled: !!projectId,
  });
};

export const useUserAudit = (params = {}) => {
  return useQuery({
    queryKey: ['user-audit-logs', params],
    queryFn: () => getUserAuditLogs(params),
  });
};

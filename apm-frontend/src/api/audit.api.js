import axiosInstance from './axios';

export const getProjectAuditLogs = async (projectId, params = {}) => {
  const { limit = 50, skip = 0 } = params;
  const response = await axiosInstance.get(`/audit/projects/${projectId}`, {
    params: { limit, skip }
  });
  return response.data;
};

export const getUserAuditLogs = async (params = {}) => {
  const { limit = 50, skip = 0 } = params;
  const response = await axiosInstance.get('/audit/user', {
    params: { limit, skip }
  });
  return response.data;
};

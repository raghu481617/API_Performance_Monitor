import apiClient from './axios';

export const getMetrics = async (projectId, range = '24h') => {
  const response = await apiClient.get(`/projects/${projectId}/metrics`, {
    params: { range }
  });
  return response.data?.data || response.data;
};

export const getTimeseries = async (projectId, range = '24h', interval = '1h') => {
  const response = await apiClient.get(`/projects/${projectId}/timeseries`, {
    params: { range, interval }
  });
  return response.data?.data || response.data;
};

export const getEndpoints = async (projectId, range = '24h', limit = 20) => {
  const response = await apiClient.get(`/projects/${projectId}/endpoints`, {
    params: { range, limit }
  });
  return response.data?.data || response.data;
};

export const getStatusCodes = async (projectId, range = '24h') => {
  const response = await apiClient.get(`/projects/${projectId}/status-codes`, {
    params: { range }
  });
  return response.data?.data || response.data;
};

import apiClient from './axios';

export const getAlerts = async (projectId) => {
  const response = await apiClient.get(`/projects/${projectId}/alerts/`);
  return response.data;
};

export const createAlert = async (projectId, alertData) => {
  const response = await apiClient.post(`/projects/${projectId}/alerts/`, alertData);
  return response.data;
};

export const deleteAlert = async (projectId, alertId) => {
  const response = await apiClient.delete(`/projects/${projectId}/alerts/${alertId}`);
  return response.data;
};

export const updateAlert = async (projectId, alertId, alertData) => {
  const response = await apiClient.patch(`/projects/${projectId}/alerts/${alertId}`, alertData);
  return response.data;
};

// If toggle is still needed, map it to updateAlert
export const toggleAlertStatus = async (projectId, alertId, active) => {
  const response = await apiClient.patch(`/projects/${projectId}/alerts/${alertId}`, { active });
  return response.data;
};

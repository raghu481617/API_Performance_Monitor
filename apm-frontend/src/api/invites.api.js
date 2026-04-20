import apiClient from './axios';

export const inviteMember = async (projectId, email, role) => {
  const response = await apiClient.post(`/invites/projects/${projectId}`, { email, role });
  return response.data;
};

export const getProjectInvites = async (projectId) => {
  const response = await apiClient.get(`/invites/projects/${projectId}`);
  return response.data;
};

export const getInviteDetails = async (token) => {
  const response = await apiClient.get(`/invites/${token}`);
  return response.data;
};

export const acceptInvite = async (token) => {
  const response = await apiClient.post(`/invites/${token}/accept`);
  return response.data;
};

export const revokeInvite = async (inviteId) => {
  const response = await apiClient.delete(`/invites/${inviteId}`);
  return response.data;
};

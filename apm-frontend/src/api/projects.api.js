import apiClient from './axios';

export const getProjects = async () => {
  const response = await apiClient.get('/projects/');
  // Handle both flat array and wrapped { data: [...] } responses
  return Array.isArray(response.data) ? response.data : response.data?.data || [];
};

export const createProject = async (projectData) => {
  const response = await apiClient.post('/projects/', projectData);
  return response.data?.data || response.data;
};

export const getProjectById = async (projectId) => {
  const response = await apiClient.get(`/projects/${projectId}`);
  return response.data?.data || response.data;
};

export const updateProject = async (projectId, projectData) => {
  const response = await apiClient.put(`/projects/${projectId}`, projectData);
  return response.data?.data || response.data;
};

export const deleteProject = async (projectId) => {
  const response = await apiClient.delete(`/projects/${projectId}`);
  return response.data?.data || response.data;
};

export const rotateApiKey = async (projectId) => {
  const response = await apiClient.post(`/projects/${projectId}/rotate-key`);
  return response.data?.data || response.data;
};

// Member Management
export const getProjectMembers = async (projectId) => {
  const response = await apiClient.get(`/projects/${projectId}/members`);
  return response.data;
};

export const addProjectMember = async (projectId, email, role = 'member') => {
  const response = await apiClient.post(`/projects/${projectId}/members`, { email, role });
  return response.data;
};

export const removeProjectMember = async (projectId, userId) => {
  const response = await apiClient.delete(`/projects/${projectId}/members/${userId}`);
  return response.data;
};

export const updateMemberRole = async (projectId, userId, role) => {
  const response = await apiClient.patch(`/projects/${projectId}/members/${userId}`, { role });
  return response.data;
};

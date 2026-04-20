import apiClient from './axios';

export const loginUser = async (credentials) => {
  const response = await apiClient.post('/auth/login', credentials);
  return response.data;
};

export const registerUser = async (userData) => {
  const response = await apiClient.post('/auth/register', userData);
  return response.data;
};

export const refreshAccessToken = async () => {
  const response = await apiClient.post('/auth/refresh', {});
  return response.data;
};

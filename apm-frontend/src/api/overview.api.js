import apiClient from './axios';

export const getOverview = async () => {
  const response = await apiClient.get('/overview/');
  return response.data;
};

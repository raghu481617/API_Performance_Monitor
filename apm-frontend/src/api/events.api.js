import apiClient from './axios';

export const getEvents = async (projectId, filters = {}) => {
  const { page = 1, limit = 50, statusCode, endpoint, dateFrom, dateTo } = filters;
  const response = await apiClient.get(`/projects/${projectId}/events`, {
    params: {
      page,
      limit,
      status_code: statusCode,
      endpoint,
      date_from: dateFrom,
      date_to: dateTo
    }
  });
  return response.data?.data || response.data;
};

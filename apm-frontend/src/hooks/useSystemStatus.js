import { useQuery } from '@tanstack/react-query';
import axiosInstance from '../api/axios';

export const useSystemStatus = () => {
  return useQuery({
    queryKey: ['system-status'],
    queryFn: async () => {
      const response = await axiosInstance.get('/status/health');
      return response.data;
    },
    refetchInterval: 30000, // Refresh every 30 seconds
  });
};

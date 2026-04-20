import { useQuery } from '@tanstack/react-query';
import { getOverview } from '../api/overview.api';

export const useOverview = () => {
  return useQuery({
    queryKey: ['overview'],
    queryFn: getOverview,
    refetchInterval: 60000, // Refresh every minute for real-time feel
  });
};

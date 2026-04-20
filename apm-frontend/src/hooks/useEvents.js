import { useQuery } from '@tanstack/react-query';
import { getEvents } from '../api/events.api';

export const useEvents = (projectId, filters) => {
  return useQuery({
    queryKey: ['events', projectId, filters],
    queryFn: () => getEvents(projectId, filters),
    enabled: !!projectId,
  });
};

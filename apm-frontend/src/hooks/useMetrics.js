import { useQuery } from '@tanstack/react-query';
import { getMetrics, getTimeseries, getEndpoints, getStatusCodes } from '../api/metrics.api';

export const useProjectMetrics = (projectId, range) => {
  return useQuery({
    queryKey: ['metrics', projectId, range],
    queryFn: () => getMetrics(projectId, range),
    enabled: !!projectId,
  });
};

export const useProjectTimeseries = (projectId, range, interval) => {
  return useQuery({
    queryKey: ['timeseries', projectId, range, interval],
    queryFn: () => getTimeseries(projectId, range, interval),
    enabled: !!projectId,
  });
};

export const useProjectEndpoints = (projectId, range, limit) => {
  return useQuery({
    queryKey: ['endpoints', projectId, range, limit],
    queryFn: () => getEndpoints(projectId, range, limit),
    enabled: !!projectId,
  });
};

export const useProjectStatusCodes = (projectId, range) => {
  return useQuery({
    queryKey: ['status-codes', projectId, range],
    queryFn: () => getStatusCodes(projectId, range),
    enabled: !!projectId,
  });
};

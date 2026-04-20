export const DUMMY_PROJECTS = [
  { 
    id: '1', 
    name: 'User Service API', 
    status: 'Healthy', 
    requests: '1.2M', 
    errorRate: '0.02%', 
    latency: '120ms',
    p95: '240ms',
    totalRequests: 1250000,
    activeAlerts: 0
  },
  { 
    id: '2', 
    name: 'Payment Gateway', 
    status: 'Warning', 
    requests: '450K', 
    errorRate: '1.5%', 
    latency: '450ms',
    p95: '890ms',
    totalRequests: 450000,
    activeAlerts: 2
  },
  { 
    id: '3', 
    name: 'Inventory Manager', 
    status: 'Healthy', 
    requests: '890K', 
    errorRate: '0.05%', 
    latency: '85ms',
    p95: '150ms',
    totalRequests: 890000,
    activeAlerts: 0
  },
  { 
    id: '4', 
    name: 'Auth Provider', 
    status: 'Healthy', 
    requests: '2.5M', 
    errorRate: '0.01%', 
    latency: '45ms',
    p95: '95ms',
    totalRequests: 2500000,
    activeAlerts: 0
  },
];

export const generateTimeSeriesData = () => {
  const data = [];
  const now = new Date();
  for (let i = 30; i >= 0; i--) {
    const time = new Date(now.getTime() - i * 2 * 60000);
    data.push({
      time: time.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      requests: Math.floor(Math.random() * 5000) + 2000,
      p50: Math.floor(Math.random() * 50) + 100,
      p95: Math.floor(Math.random() * 100) + 250,
      p99: Math.floor(Math.random() * 200) + 450,
      errors: Math.floor(Math.random() * 50)
    });
  }
  return data;
};

export const TIME_SERIES_DATA = generateTimeSeriesData();

export const DUMMY_LOGS = [
  { id: 1, time: '2026-04-19 10:45:01', method: 'GET', endpoint: '/api/v1/users', status: 200, latency: '102ms', message: 'User profile fetched' },
  { id: 2, time: '2026-04-19 10:45:05', method: 'POST', endpoint: '/api/v1/payments', status: 500, latency: '1.2s', message: 'Database connection timeout' },
  { id: 3, time: '2026-04-19 10:45:10', method: 'GET', endpoint: '/api/v1/inventory', status: 200, latency: '45ms', message: 'Inventory list retrieved' },
  { id: 4, time: '2026-04-19 10:45:15', method: 'PUT', endpoint: '/api/v1/users/profile', status: 201, latency: '210ms', message: 'Profile updated successfully' },
  { id: 5, time: '2026-04-19 10:45:20', method: 'GET', endpoint: '/api/v1/auth/session', status: 200, latency: '30ms', message: 'Session validated' },
];

export const DUMMY_ENDPOINTS = [
  { path: '/api/v1/users', method: 'GET', requests: '450K', avgLatency: '112ms', errorRate: '0.01%' },
  { path: '/api/v1/payments', method: 'POST', requests: '120K', avgLatency: '450ms', errorRate: '2.4%' },
  { path: '/api/v1/auth/login', method: 'POST', requests: '89K', avgLatency: '85ms', errorRate: '0.05%' },
  { path: '/api/v1/products', method: 'GET', requests: '1.2M', avgLatency: '45ms', errorRate: '0.001%' },
];

export const DUMMY_ALERTS = [
  { id: 1, title: 'High Error Rate', severity: 'Critical', project: 'Payment Gateway', time: '2 mins ago', message: 'Error rate exceeded 5% threshold' },
  { id: 2, title: 'Latency Spike', severity: 'Warning', project: 'User Service API', time: '15 mins ago', message: 'P99 latency reached 1.5s' },
  { id: 3, title: 'Database Connection Timeout', severity: 'Critical', project: 'Auth Provider', time: '1 hour ago', message: 'Lost connection to primary DB cluster' },
];

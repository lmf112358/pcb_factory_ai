import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 模型管理服务 API
export const modelApi = {
  // 工厂
  getFactories: () => api.get('/api/v1/factories'),
  createFactory: (data: any) => api.post('/api/v1/factories', data),
  getFactory: (id: string) => api.get(`/api/v1/factories/${id}`),

  // 工序
  getProcesses: (params?: any) => api.get('/api/v1/processes', { params }),
  createProcess: (data: any) => api.post('/api/v1/processes', data),
  getProcess: (id: string) => api.get(`/api/v1/processes/${id}`),

  // 计算
  calculateStatic: (data: any) => api.post('/api/v1/calculations/static', data),
  calculateDynamic: (data: any) => api.post('/api/v1/calculations/dynamic', data),
  calculateKFactor: (data: any) => api.post('/api/v1/calculations/k-factor', data),
  calculateDesignBoundaries: (dynamic_lower: number, dynamic_upper: number) =>
    api.post('/api/v1/calculations/design-boundaries', null, {
      params: { dynamic_lower, dynamic_upper },
    }),

  // 模型版本
  getVersions: (params?: any) => api.get('/api/v1/models', { params }),
  createVersion: (data: any) => api.post('/api/v1/models', data),
  lockVersion: (id: string) => api.post(`/api/v1/models/${id}/lock`),
  publishVersion: (id: string) => api.post(`/api/v1/models/${id}/publish`),
};

// NL服务 API
export const nlApi = {
  chat: (data: any) => api.post('/api/v1/chat', data),
  extract: (data: any) => api.post('/api/v1/extraction', data),
  classifyIntent: (text: string) => api.post('/api/v1/intent', { text }),
};

export default api;

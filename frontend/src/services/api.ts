import axios from 'axios';
import {
  ActionItem,
  AgentCard,
  AgentRun,
  Alert,
  AuthResponse,
  DashboardSummary,
  Equipment,
  EquipmentDetail,
  ImportPreviewResponse,
  ImportUploadResponse,
  OemUrgency,
  Plant,
  ResearchJob,
  TimelineItem,
  UrgencyBreakdown,
  User,
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('neobram_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 || error.response?.status === 403) {
      if (!window.location.pathname.includes('/login')) {
        localStorage.removeItem('neobram_token');
        localStorage.removeItem('neobram_user');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// Auth
export const authApi = {
  login: async (email: string, password: string): Promise<AuthResponse> => {
    const res = await api.post('/auth/login', { email, password });
    return res.data;
  },
  me: async (): Promise<User> => {
    const res = await api.get('/auth/me');
    return res.data;
  },
};

// Dashboard
export const dashboardApi = {
  getSummary: async (plantId?: string, mfgId?: string): Promise<DashboardSummary> => {
    const res = await api.get('/dashboard/summary', { params: { plant_id: plantId, manufacturer_id: mfgId } });
    return res.data;
  },
  getTimeline: async (plantId?: string, mfgId?: string): Promise<TimelineItem[]> => {
    const res = await api.get('/dashboard/timeline', { params: { plant_id: plantId, manufacturer_id: mfgId } });
    return res.data;
  },
  getUrgency: async (plantId?: string, mfgId?: string): Promise<UrgencyBreakdown[]> => {
    const res = await api.get('/dashboard/urgency', { params: { plant_id: plantId, manufacturer_id: mfgId } });
    return res.data;
  },
  getOemUrgency: async (plantId?: string): Promise<OemUrgency[]> => {
    const res = await api.get('/dashboard/oem-urgency', { params: { plant_id: plantId } });
    return res.data;
  },
  getActionItems: async (plantId?: string, limit = 10): Promise<ActionItem[]> => {
    const res = await api.get('/dashboard/action-items', { params: { plant_id: plantId, limit } });
    return res.data;
  },
};

// Plants
export const plantsApi = {
  list: async (): Promise<Plant[]> => {
    const res = await api.get('/plants');
    return res.data;
  },
  get: async (id: string): Promise<Plant> => {
    const res = await api.get(`/plants/${id}`);
    return res.data;
  },
  create: async (data: Partial<Plant>): Promise<Plant> => {
    const res = await api.post('/plants', data);
    return res.data;
  },
  delete: async (id: string): Promise<void> => {
    await api.delete(`/plants/${id}`);
  },
};

// Equipment
export const equipmentApi = {
  list: async (params?: { plant_id?: string; manufacturer_id?: string; urgency?: string; search?: string; status?: string }): Promise<Equipment[]> => {
    const res = await api.get('/equipment', { params });
    return res.data;
  },
  get: async (id: string): Promise<EquipmentDetail> => {
    const res = await api.get(`/equipment/${id}`);
    return res.data;
  },
  create: async (data: any): Promise<Equipment> => {
    const res = await api.post('/equipment', data);
    return res.data;
  },
};

// Imports
export const importsApi = {
  upload: async (file: File, plantId?: string): Promise<ImportUploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    if (plantId) formData.append('plant_id', plantId);
    const res = await api.post('/imports/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  },
  preview: async (importId: string, mapping: Record<string, string>, plantId?: string): Promise<ImportPreviewResponse> => {
    const res = await api.post(`/imports/${importId}/preview`, { mapping, plant_id: plantId });
    return res.data;
  },
  commit: async (importId: string, mapping: Record<string, string>, plantId?: string) => {
    const res = await api.post(`/imports/${importId}/commit`, { mapping, plant_id: plantId });
    return res.data;
  },
};

// Research
export const researchApi = {
  researchEquipment: async (id: string) => {
    const res = await api.post(`/research/equipment/${id}`);
    return res.data;
  },
  triggerBatch: async (payload: { plant_id?: string; filter_urgency?: string; equipment_ids?: string[] }) => {
    const res = await api.post('/research/batch', payload);
    return res.data;
  },
  listJobs: async (): Promise<ResearchJob[]> => {
    const res = await api.get('/research/jobs');
    return res.data;
  },
};

// Agents
export const agentsApi = {
  getCards: async (): Promise<AgentCard[]> => {
    const res = await api.get('/agents');
    return res.data;
  },
  getRuns: async (): Promise<AgentRun[]> => {
    const res = await api.get('/agents/runs');
    return res.data;
  },
};

// Alerts
export const alertsApi = {
  list: async (params?: { status?: string; severity?: string }): Promise<Alert[]> => {
    const res = await api.get('/alerts', { params });
    return res.data;
  },
  takeAction: async (id: string, action: 'acknowledge' | 'resolve' | 'dismiss') => {
    const res = await api.post(`/alerts/${id}/action`, { action });
    return res.data;
  },
};

// Settings
export const settingsApi = {
  get: async () => {
    const res = await api.get('/settings');
    return res.data;
  },
  update: async (data: any) => {
    const res = await api.post('/settings', data);
    return res.data;
  },
};

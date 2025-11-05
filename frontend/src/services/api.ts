import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface MonitoredRoute {
  id: number;
  origin: string;
  destination: string;
  departure_date: string;
  return_date?: string;
  cabin_class?: string;
  adults?: number;
  children?: number;
  infants?: number;
  drop_threshold?: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface PriceAlert {
  id: number;
  route_id: number;
  alert_type: string;
  old_price?: number;
  new_price: number;
  drop_percentage?: number;
  currency: string;
  airline?: string;
  booking_url?: string;
  message: string;
  channels_sent: string[];
  is_sent: boolean;
  created_at: string;
  sent_at?: string;
}

export interface RouteCreate {
  origin: string;
  destination: string;
  departure_date: string;
  return_date?: string;
  cabin_class?: string;
  adults?: number;
  children?: number;
  infants?: number;
  drop_threshold?: number;
}

export interface HealthStatus {
  status: string;
  database: string;
  redis: string;
  timestamp: string;
}

export interface DashboardStats {
  total_routes: number;
  active_routes: number;
  total_alerts: number;
  recent_alerts: number;
}

export const api = {
  getRoutes: async (): Promise<MonitoredRoute[]> => {
    const response = await apiClient.get('/routes');
    return response.data;
  },

  getRoute: async (routeId: number): Promise<MonitoredRoute> => {
    const response = await apiClient.get(`/routes/${routeId}`);
    return response.data;
  },

  createRoute: async (route: RouteCreate): Promise<MonitoredRoute> => {
    const response = await apiClient.post('/routes', route);
    return response.data;
  },

  deleteRoute: async (routeId: number): Promise<void> => {
    await apiClient.delete(`/routes/${routeId}`);
  },

  getAlerts: async (limit: number = 50): Promise<PriceAlert[]> => {
    const response = await apiClient.get(`/alerts?limit=${limit}`);
    return response.data;
  },

  getRouteAlerts: async (routeId: number, limit: number = 50): Promise<PriceAlert[]> => {
    const response = await apiClient.get(`/routes/${routeId}/alerts?limit=${limit}`);
    return response.data;
  },

  getHealth: async (): Promise<HealthStatus> => {
    const response = await apiClient.get('/health');
    return response.data;
  },

  getDashboardStats: async (): Promise<DashboardStats> => {
    const routes = await api.getRoutes();
    const alerts = await api.getAlerts(1000);
    
    const now = new Date();
    const oneDayAgo = new Date(now.getTime() - 24 * 60 * 60 * 1000);
    
    return {
      total_routes: routes.length,
      active_routes: routes.filter(r => r.is_active).length,
      total_alerts: alerts.length,
      recent_alerts: alerts.filter(a => new Date(a.created_at) > oneDayAgo).length,
    };
  },
};

export default api;

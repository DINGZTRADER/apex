/**
 * Axios API client with tenant-aware interceptors.
 */
import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';
import { useAuthStore } from '@/stores/auth';

const getApiUrl = () => {
    const url = import.meta.env.VITE_API_URL || '/api/v1';
    if (url.startsWith('http') && !url.endsWith('/api/v1')) {
        return `${url.replace(/\/$/, '')}/api/v1`;
    }
    return url;
};

const API_URL = getApiUrl();

export const apiClient = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
    timeout: 30000,
});

// Request interceptor - add auth token and tenant header
apiClient.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
        const { accessToken, tenant } = useAuthStore.getState();

        if (accessToken) {
            config.headers.Authorization = `Bearer ${accessToken}`;
        }

        if (tenant?.code) {
            config.headers['X-Tenant-Code'] = tenant.code;
        }

        return config;
    },
    (error) => Promise.reject(error)
);

// Response interceptor - handle token refresh
apiClient.interceptors.response.use(
    (response) => response,
    async (error: AxiosError) => {
        const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };

        // Handle 401 - try refresh token
        if (error.response?.status === 401 && !originalRequest._retry) {
            originalRequest._retry = true;

            const { refreshToken, setTokens, logout } = useAuthStore.getState();

            if (refreshToken) {
                try {
                    const response = await axios.post(`${API_URL}/auth/refresh`, {
                        refresh_token: refreshToken,
                    });

                    const { access_token, refresh_token } = response.data;
                    setTokens(access_token, refresh_token);

                    originalRequest.headers.Authorization = `Bearer ${access_token}`;
                    return apiClient(originalRequest);
                } catch {
                    logout();
                }
            } else {
                logout();
            }
        }

        return Promise.reject(error);
    }
);

// API endpoints
export const api = {
    auth: {
        login: (email: string, password: string, tenantCode: string) => {
            const formData = new URLSearchParams();
            formData.append('username', email);
            formData.append('password', password);
            formData.append('client_id', tenantCode);

            return apiClient.post('/auth/login', formData, {
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            });
        },
        refresh: (refreshToken: string) =>
            apiClient.post('/auth/refresh', { refresh_token: refreshToken }),
        me: () => apiClient.get('/auth/me'),
    },

    dashboard: {
        overview: (startDate?: string, endDate?: string) =>
            apiClient.get('/dashboard/overview', { params: { start_date: startDate, end_date: endDate } }),
        revenue: (year?: number) =>
            apiClient.get('/dashboard/revenue', { params: { year } }),
        outstanding: () =>
            apiClient.get('/dashboard/outstanding'),
        arAging: () =>
            apiClient.get('/dashboard/ar-aging'),
        expenses: (year?: number, month?: number) =>
            apiClient.get('/dashboard/expenses', { params: { year, month } }),
        cashVsBilled: (periods?: number) =>
            apiClient.get('/dashboard/cash-vs-billed', { params: { periods } }),
    },

    finance: {
        invoices: {
            list: (params?: { status?: string; student_id?: string; limit?: number; offset?: number }) =>
                apiClient.get('/finance/invoices', { params }),
            get: (id: string) =>
                apiClient.get(`/finance/invoices/${id}`),
            create: (data: any) =>
                apiClient.post('/finance/invoices', data),
            send: (id: string) =>
                apiClient.post(`/finance/invoices/${id}/send`),
        },
        payments: {
            record: (data: any) =>
                apiClient.post('/finance/payments', data),
            forInvoice: (invoiceId: string) =>
                apiClient.get(`/finance/invoices/${invoiceId}/payments`),
        },
        feeStructures: {
            list: (activeOnly?: boolean) =>
                apiClient.get('/finance/fee-structures', { params: { active_only: activeOnly } }),
            create: (data: any) =>
                apiClient.post('/finance/fee-structures', data),
        },
    },

    students: {
        list: (params?: { status?: string; program?: string; search?: string; limit?: number; offset?: number }) =>
            apiClient.get('/students', { params }),
        get: (id: string) =>
            apiClient.get(`/students/${id}`),
        create: (data: any) =>
            apiClient.post('/students', data),
        update: (id: string, data: any) =>
            apiClient.patch(`/students/${id}`, data),
        portal: {
            profile: () => apiClient.get('/students/portal/profile'),
            invoices: (status?: string) =>
                apiClient.get('/students/portal/invoices', { params: { status_filter: status } }),
            payments: () => apiClient.get('/students/portal/payments'),
            balance: () => apiClient.get('/students/portal/balance'),
            academic: () => apiClient.get('/students/portal/academic'),
        },
    },

    payments: {
        initiate: (data: { invoice_id: string; amount: number; gateway: string; callback_url?: string }) =>
            apiClient.post('/payments/initiate', data),
        verify: (reference: string, gateway: string) =>
            apiClient.post('/payments/verify', { reference, gateway }),
        gateways: () =>
            apiClient.get('/payments/gateways'),
    },

    tenants: {
        list: () => apiClient.get('/tenants'),
        get: (id: string) => apiClient.get(`/tenants/${id}`),
        create: (data: any) => apiClient.post('/tenants', data),
        update: (id: string, data: any) => apiClient.patch(`/tenants/${id}`, data),
        theme: {
            get: (id: string) => apiClient.get(`/tenants/${id}/theme`),
            update: (id: string, data: any) => apiClient.put(`/tenants/${id}/theme`, data),
        },
        features: {
            list: (id: string) => apiClient.get(`/tenants/${id}/features`),
            toggle: (id: string, featureKey: string, enabled: boolean) =>
                apiClient.put(`/tenants/${id}/features/${featureKey}`, null, { params: { enabled } }),
        },
    },
};

export default apiClient;

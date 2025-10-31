import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// Export axios for use in interceptor
export { axios };

// Create axios instance
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if available
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for token refresh
let isRefreshing = false;
let failedQueue = [];

const processQueue = (error, token = null) => {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });

  failedQueue = [];
};

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // If error is 401 and we haven't tried to refresh yet
    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        // If already refreshing, queue this request
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        }).then(token => {
          originalRequest.headers['Authorization'] = 'Bearer ' + token;
          return apiClient(originalRequest);
        }).catch(err => {
          return Promise.reject(err);
        });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      const refreshToken = localStorage.getItem('refresh_token');

      if (!refreshToken) {
        // No refresh token, logout
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        window.location.href = '/';
        return Promise.reject(error);
      }

      try {
        // Call refresh endpoint (without interceptor to avoid infinite loop)
        const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
          refresh_token: refreshToken
        });

        const { access_token, refresh_token: new_refresh_token } = response.data;

        // Save new tokens
        localStorage.setItem('access_token', access_token);
        localStorage.setItem('refresh_token', new_refresh_token);

        // Update authorization header
        apiClient.defaults.headers.common['Authorization'] = 'Bearer ' + access_token;
        originalRequest.headers['Authorization'] = 'Bearer ' + access_token;

        processQueue(null, access_token);
        isRefreshing = false;

        // Retry original request
        return apiClient(originalRequest);
      } catch (refreshError) {
        processQueue(refreshError, null);
        isRefreshing = false;

        // Refresh failed, logout
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        window.location.href = '/';

        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (userData) => apiClient.post('/auth/register', userData),
  login: (credentials) => apiClient.post('/auth/login', credentials),
  getCurrentUser: () => apiClient.get('/auth/me'),
  refreshToken: (refreshToken) => apiClient.post('/auth/refresh', { refresh_token: refreshToken }),
};

// Files API
export const filesAPI = {
  uploadFile: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return apiClient.post('/files/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
  getMyFiles: (limit = 20, offset = 0) =>
    apiClient.get(`/files/?limit=${limit}&offset=${offset}`),
  searchFiles: (query, limit = 20, offset = 0) =>
    apiClient.get(`/files/search?q=${query}&limit=${limit}&offset=${offset}`),
  getFileInfo: (fileId) => apiClient.get(`/files/${fileId}`),
  downloadFile: (fileId) => `${API_BASE_URL}/files/${fileId}/download`,
  streamFile: (fileId) => `${API_BASE_URL}/files/${fileId}/stream`,
  updateFile: (fileId, data) => apiClient.patch(`/files/${fileId}`, data),
  deleteFile: (fileId) => apiClient.delete(`/files/${fileId}`),
};

// Permissions API
export const permissionsAPI = {
  addPermission: (fileId, data) =>
    apiClient.post(`/files/${fileId}/permissions`, data),
  getPermissions: (fileId) =>
    apiClient.get(`/files/${fileId}/permissions`),
  updatePermission: (fileId, permissionId, data) =>
    apiClient.patch(`/files/${fileId}/permissions/${permissionId}`, data),
  deletePermission: (fileId, permissionId) =>
    apiClient.delete(`/files/${fileId}/permissions/${permissionId}`),
};

// Shared Links API
export const sharedLinksAPI = {
  createSharedLink: (fileId, data) =>
    apiClient.post(`/files/${fileId}/shared-links`, data),
  getSharedLinks: (fileId) =>
    apiClient.get(`/files/${fileId}/shared-links`),
  getFileByToken: (token) =>
    apiClient.get(`/shared/${token}`),
  downloadByToken: (token) =>
    `${API_BASE_URL}/shared/${token}/download`,
  streamByToken: (token) =>
    `${API_BASE_URL}/shared/${token}/stream`,
  deactivateLink: (fileId, linkId) =>
    apiClient.patch(`/files/${fileId}/shared-links/${linkId}/deactivate`),
  deleteLink: (fileId, linkId) =>
    apiClient.delete(`/files/${fileId}/shared-links/${linkId}`),
};

export default apiClient;

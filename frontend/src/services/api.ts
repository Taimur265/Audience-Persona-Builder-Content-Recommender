import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor for token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth
export const authAPI = {
  register: (data: { email: string; password: string; full_name?: string }) =>
    api.post('/auth/register', data),
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),
  refresh: (refresh_token: string) =>
    api.post('/auth/refresh', { refresh_token }),
}

// Users
export const usersAPI = {
  me: () => api.get('/users/me'),
  update: (data: any) => api.put('/users/me', data),
}

// Channels
export const channelsAPI = {
  list: () => api.get('/channels'),
  connectYouTube: () => api.get('/channels/connect/youtube'),
  connectTikTok: () => api.get('/channels/connect/tiktok'),
  disconnect: (channelId: string) => api.delete(`/channels/${channelId}`),
  sync: (channelId: string) => api.post(`/channels/${channelId}/sync`),
  status: (channelId: string) => api.get(`/channels/${channelId}/status`),
}

// Analytics
export const analyticsAPI = {
  overview: (channelId: string, params?: any) =>
    api.get(`/analytics/${channelId}/overview`, { params }),
  demographics: (channelId: string) =>
    api.get(`/analytics/${channelId}/demographics`),
  videos: (channelId: string, params?: any) =>
    api.get(`/analytics/${channelId}/videos`, { params }),
  videoDetail: (channelId: string, videoId: string) =>
    api.get(`/analytics/${channelId}/videos/${videoId}`),
  commentsAnalysis: (channelId: string) =>
    api.get(`/analytics/${channelId}/comments/analysis`),
}

// Personas
export const personasAPI = {
  list: (channelId: string) => api.get(`/personas/${channelId}`),
  generate: (channelId: string, n_personas: number = 3) =>
    api.post(`/personas/${channelId}/generate?n_personas=${n_personas}`),
  get: (channelId: string, personaId: string) =>
    api.get(`/personas/${channelId}/${personaId}`),
  update: (channelId: string, personaId: string, data: any) =>
    api.put(`/personas/${channelId}/${personaId}`, data),
  delete: (channelId: string, personaId: string) =>
    api.delete(`/personas/${channelId}/${personaId}`),
  compare: (channelId: string, personaIds: string[]) =>
    api.get(`/personas/${channelId}/compare?persona_ids=${personaIds.join(',')}`),
}

// Recommendations
export const recommendationsAPI = {
  list: (channelId: string, params?: any) =>
    api.get(`/recommendations/${channelId}`, { params }),
  generate: (channelId: string, count: number = 10) =>
    api.post(`/recommendations/${channelId}/generate?count=${count}`),
  get: (channelId: string, recId: string) =>
    api.get(`/recommendations/${channelId}/${recId}`),
  update: (channelId: string, recId: string, data: any) =>
    api.put(`/recommendations/${channelId}/${recId}`, data),
  contentGaps: (channelId: string) =>
    api.get(`/recommendations/${channelId}/content-gaps`),
}

// Competitors
export const competitorsAPI = {
  list: (channelId: string) => api.get(`/competitors/${channelId}`),
  add: (channelId: string, data: any) =>
    api.post(`/competitors/${channelId}`, data),
  delete: (channelId: string, competitorId: string) =>
    api.delete(`/competitors/${channelId}/${competitorId}`),
  comparison: (channelId: string) =>
    api.get(`/competitors/${channelId}/comparison`),
}

// Calendar
export const calendarAPI = {
  list: (channelId: string, params?: any) =>
    api.get(`/calendar/${channelId}`, { params }),
  create: (channelId: string, data: any) =>
    api.post(`/calendar/${channelId}`, data),
  update: (channelId: string, itemId: string, data: any) =>
    api.put(`/calendar/${channelId}/${itemId}`, data),
  delete: (channelId: string, itemId: string) =>
    api.delete(`/calendar/${channelId}/${itemId}`),
  optimalSlots: (channelId: string) =>
    api.get(`/calendar/${channelId}/optimal-slots`),
}

// A/B Tests
export const abTestsAPI = {
  list: (channelId: string) => api.get(`/ab-tests/${channelId}`),
  generate: (channelId: string) => api.post(`/ab-tests/${channelId}/generate`),
  update: (channelId: string, testId: string, data: any) =>
    api.put(`/ab-tests/${channelId}/${testId}`, data),
}

// Export
export const exportAPI = {
  personasPdf: (channelId: string) =>
    api.get(`/export/${channelId}/personas/pdf`, { responseType: 'blob' }),
  recommendationsCsv: (channelId: string) =>
    api.get(`/export/${channelId}/recommendations/csv`, { responseType: 'blob' }),
  report: (channelId: string) =>
    api.get(`/export/${channelId}/report`, { responseType: 'blob' }),
}

export default api

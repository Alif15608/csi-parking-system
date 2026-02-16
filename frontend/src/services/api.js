import axios from 'axios'

const API_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const parkingAPI = {
  // Dashboard
  getDashboardSummary: (date = null) => {
    const params = date ? `?date=${date}` : ''
    return api.get(`/dashboard/summary/${params}`)
  },
  getHourlyUsage: (zone, date = null) => {
    let url = `/dashboard/hourly_usage/?zone=${zone}`
    if (date) url += `&date=${date}`
    return api.get(url)
  },
  getDeviceStatus: () => api.get('/dashboard/device_status/'),

  // Devices
  getDevices: () => api.get('/devices/'),
  getDeviceByCode: (code) => api.get(`/devices/${code}/`),

  // Alerts
  getAlerts: () => api.get('/alerts/'),
  getActiveAlerts: () => api.get('/alerts/active_alerts/'),
  getAlertsByServe: (severity) => api.get(`/alerts/by_severity/?severity=${severity}`),
  acknowledgeAlert: (alertId) => api.post(`/alerts/${alertId}/acknowledge/`),

  // Zones
  getZones: () => api.get('/zones/'),

  // Facilities
  getFacilities: () => api.get('/facilities/'),

  // Telemetry
  createTelemetry: (data) => api.post('/telemetry/', data),
  bulkCreateTelemetry: (telemetries) => api.post('/telemetry/bulk/', { telemetries }),

  // Parking Logs
  createParkingLog: (data) => api.post('/parking-log/', data),
}

export default api

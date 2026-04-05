const BASE_URL = import.meta.env.VITE_API_URL || ''

async function request(path, options = {}) {
  const url = `${BASE_URL}${path}`
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(`API ${res.status}: ${text}`)
  }
  return res.json()
}

export const api = {
  // Logs
  getLogs: (params = {}) => {
    const qs = new URLSearchParams(
      Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== '')),
    ).toString()
    return request(`/api/logs${qs ? '?' + qs : ''}`)
  },
  getLog: (id) => request(`/api/logs/${id}`),
  createLog: (entry) => request('/api/logs', { method: 'POST', body: JSON.stringify(entry) }),

  // Analytics
  getSummary: (params = {}) => {
    const qs = new URLSearchParams(
      Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== '')),
    ).toString()
    return request(`/api/analytics/summary${qs ? '?' + qs : ''}`)
  },
  getCostData: (params = {}) => {
    const qs = new URLSearchParams(
      Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== '')),
    ).toString()
    return request(`/api/analytics/cost${qs ? '?' + qs : ''}`)
  },
  getLatencyData: (params = {}) => {
    const qs = new URLSearchParams(
      Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== '')),
    ).toString()
    return request(`/api/analytics/latency${qs ? '?' + qs : ''}`)
  },
  getModelsData: (params = {}) => {
    const qs = new URLSearchParams(
      Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== '')),
    ).toString()
    return request(`/api/analytics/models${qs ? '?' + qs : ''}`)
  },
  getErrorsData: (params = {}) => {
    const qs = new URLSearchParams(
      Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== '')),
    ).toString()
    return request(`/api/analytics/errors${qs ? '?' + qs : ''}`)
  },
  getTokensData: (params = {}) => {
    const qs = new URLSearchParams(
      Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== '')),
    ).toString()
    return request(`/api/analytics/tokens${qs ? '?' + qs : ''}`)
  },

  // Alerts
  getAlerts: () => request('/api/alerts'),
  createAlert: (rule) => request('/api/alerts', { method: 'POST', body: JSON.stringify(rule) }),
  updateAlert: (id, rule) =>
    request(`/api/alerts/${id}`, { method: 'PUT', body: JSON.stringify(rule) }),
  deleteAlert: (id) => request(`/api/alerts/${id}`, { method: 'DELETE' }),
  evaluateAlerts: () => request('/api/alerts/evaluate'),
}

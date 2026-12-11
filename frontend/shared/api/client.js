const DEFAULT_ERROR = 'The request could not be completed.'

export function createApiClient({ baseUrl, getToken, onUnauthorized, useMock = false, mockRequest }) {
  async function request(path, { method = 'GET', body, auth = true, responseType = 'json' } = {}) {
    if (useMock) {
      if (!mockRequest) throw new Error('Mock mode is enabled but no mock adapter is configured.')
      return mockRequest({ path, method, body, responseType })
    }
    if (!baseUrl) throw new Error('API base URL is not configured. Set VITE_API_BASE_URL or EXPO_PUBLIC_API_BASE_URL.')

    const headers = { Accept: responseType === 'blob' ? 'application/pdf' : 'application/json' }
    if (body !== undefined) headers['Content-Type'] = 'application/json'
    const token = auth ? await getToken?.() : null
    if (auth && !token) {
      const error = new Error('Please sign in to continue.')
      error.code = 'AUTH_REQUIRED'
      error.status = 401
      throw error
    }
    if (token) headers.Authorization = `Bearer ${token}`

    let response
    try {
      response = await fetch(`${baseUrl.replace(/\/$/, '')}${path}`, {
        method, headers, body: body === undefined ? undefined : JSON.stringify(body),
      })
    } catch (cause) {
      const error = new Error('Could not reach the API. Check the server and API URL.')
      error.code = 'NETWORK_ERROR'
      error.cause = cause
      throw error
    }

    if (responseType === 'blob' && response.ok) return response.blob()
    const data = response.status === 204 ? null : await response.json().catch(() => null)
    if (!response.ok) {
      const detail = typeof data?.detail === 'string' ? data.detail : data?.detail?.[0]?.msg
      const error = new Error(detail || DEFAULT_ERROR)
      error.code = data?.code || (response.status === 401 ? 'AUTH_INVALID_CREDENTIALS' : undefined)
      error.status = response.status
      error.retryAfter = response.headers.get('Retry-After')
      if (response.status === 401 && auth) onUnauthorized?.()
      throw error
    }
    return data
  }

  const get = (path) => request(path)
  const post = (path, body) => request(path, { method: 'POST', body })
  return {
    request,
    health: () => request('/health', { auth: false }),
    login: ({ email, password }) => request('/auth/login', { method: 'POST', body: { email, password }, auth: false }),
    register: ({ name, email, password, role, consent_confirmed }) => request('/auth/register', { method: 'POST', body: { name, email, password, role, consent_confirmed }, auth: false }),
    getMe: () => get('/auth/me'),
    listClasses: () => get('/classes'),
    createClass: ({ name }) => post('/classes', { name }),
    joinClass: ({ join_code }) => post('/classes/join', { join_code }),
    getStudents: (id) => get(`/classes/${encodeURIComponent(id)}/students`),
    listScenarios: ({ language, class_id } = {}) => {
      const query = new URLSearchParams()
      if (language) query.set('language', language)
      if (class_id) query.set('class_id', class_id)
      return get(`/scenarios${query.size ? `?${query}` : ''}`)
    },
    createScenario: (data) => post('/scenarios', data),
    updateScenario: (id, data) => request(`/scenarios/${encodeURIComponent(id)}`, { method: 'PUT', body: data }),
    deleteScenario: (id) => request(`/scenarios/${encodeURIComponent(id)}`, { method: 'DELETE' }),
    createAssignment: (classId, data) => post(`/classes/${encodeURIComponent(classId)}/assignments`, data),
    getClassAssignments: (id) => get(`/classes/${encodeURIComponent(id)}/assignments`),
    getMyAssignments: () => get('/me/assignments'),
    startSession: ({ scenario_id, level, assignment_id = null }) => post('/sessions', { scenario_id, level, assignment_id }),
    sendMessage: (id, text) => post(`/sessions/${encodeURIComponent(id)}/messages`, { text }),
    getHelp: (id) => post(`/sessions/${encodeURIComponent(id)}/help`),
    translate: (id, word, target_lang) => post(`/sessions/${encodeURIComponent(id)}/translate`, { word, target_lang }),
    endSession: (id) => post(`/sessions/${encodeURIComponent(id)}/end`),
    getSession: (id) => get(`/sessions/${encodeURIComponent(id)}`),
    getMySessions: () => get('/me/sessions'),
    getDashboard: (id) => get(`/classes/${encodeURIComponent(id)}/dashboard`),
    downloadReport: (id) => request(`/classes/${encodeURIComponent(id)}/report.pdf`, { responseType: 'blob' }),
  }
}

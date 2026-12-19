const API_PREFIX = '/api/v1'

export function createApiClient({
  baseUrl,
  getToken,
  useMock = false,
  mockRequest,
  onUnauthorized,
}) {
  async function request(path, { method = 'GET', body, auth = true } = {}) {
    if (useMock) {
      if (!mockRequest) throw new Error('Le mode mock est activé sans mockRequest.')
      return mockRequest({ path, method, body })
    }

    const headers = { Accept: 'application/json' }
    if (body !== undefined) headers['Content-Type'] = 'application/json'

    const token = auth ? await getToken?.() : null
    if (token) headers.Authorization = `Bearer ${token}`

    let response
    try {
      response = await fetch(`${baseUrl.replace(/\/$/, '')}${API_PREFIX}${path}`, {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body),
      })
    } catch {
      throw new Error(
        "Impossible de joindre le backend. Vérifie qu'il est démarré et que VITE_API_URL est correct.",
      )
    }

    if (response.ok && response.headers.get('content-type')?.includes('application/pdf')) {
      return response.blob()
    }

    const data = response.status === 204
      ? null
      : await response.json().catch(() => null)

    if (!response.ok) {
      if (response.status === 401 && auth) onUnauthorized?.()
      const error = new Error(data?.detail || `Erreur API (${response.status}).`)
      error.code = data?.code
      error.status = response.status
      throw error
    }

    return data
  }

  const query = (params) => {
    const search = new URLSearchParams()
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') search.set(key, value)
    })
    const suffix = search.toString()
    return suffix ? `?${suffix}` : ''
  }

  return {
    health: () => request('/health', { auth: false }),

    login: ({ email, password }) =>
      request('/auth/login', {
        method: 'POST',
        body: { email, password },
        auth: false,
      }),

    register: ({ name, email, password, role = 'student', consent_confirmed }) =>
      request('/auth/register', {
        method: 'POST',
        body: { name, email, password, role, consent_confirmed },
        auth: false,
      }),

    getMe: () => request('/auth/me'),
    getScenarios: (language, classId) =>
      request(`/scenarios${query({ language, class_id: classId })}`),

    listClasses: () => request('/classes'),
    createClass: ({ name }) =>
      request('/classes', { method: 'POST', body: { name } }),
    joinClass: ({ join_code }) =>
      request('/classes/join', { method: 'POST', body: { join_code } }),
    getStudents: (classId) => request(`/classes/${classId}/students`),
    getDashboard: (classId) => request(`/classes/${classId}/dashboard`),
    getReport: (classId) => request(`/classes/${classId}/report.pdf`),

    createScenario: (body) => request('/scenarios', { method: 'POST', body }),
    updateScenario: (id, body) => request(`/scenarios/${id}`, { method: 'PUT', body }),
    deleteScenario: (id) => request(`/scenarios/${id}`, { method: 'DELETE' }),
    getAssignments: (classId) => request(`/classes/${classId}/assignments`),
    createAssignment: (classId, body) =>
      request(`/classes/${classId}/assignments`, { method: 'POST', body }),
    getMyAssignments: () => request('/me/assignments'),
    getHistory: () => request('/me/sessions'),

    startSession: ({ scenario_id, level, assignment_id = null }) =>
      request('/sessions', {
        method: 'POST',
        body: { scenario_id, level, assignment_id },
      }),
    sendMessage: (sessionId, text) =>
      request(`/sessions/${sessionId}/messages`, {
        method: 'POST',
        body: { text },
      }),
    getHelp: (sessionId) =>
      request(`/sessions/${sessionId}/help`, { method: 'POST' }),
    translate: (sessionId, body) =>
      request(`/sessions/${sessionId}/translate`, { method: 'POST', body }),
    endSession: (sessionId) =>
      request(`/sessions/${sessionId}/end`, { method: 'POST' }),
    getSession: (sessionId) => request(`/sessions/${sessionId}`),
  }
}

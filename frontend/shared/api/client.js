const API_PREFIX = '/api/v1'

export function createApiClient({ baseUrl, getToken, useMock, mockRequest }) {
  async function request(path, { method = 'GET', body, auth = true } = {}) {
    if (useMock) {
      return mockRequest({ path, method, body })
    }

    const headers = { Accept: 'application/json' }

    if (body !== undefined) {
      headers['Content-Type'] = 'application/json'
    }

    const token = auth ? await getToken?.() : null
    if (token) {
      headers.Authorization = `Bearer ${token}`
    }

    const response = await fetch(
      `${baseUrl.replace(/\/$/, '')}${API_PREFIX}${path}`,
      {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body),
      },
    )

    const data =
      response.status === 204 ? null : await response.json().catch(() => null)

    if (!response.ok) {
      const error = new Error(data?.detail || 'وقع مشكل. حاول مرة أخرى.')
      error.code = data?.code
      error.status = response.status
      throw error
    }

    return data
  }

  return {
    login: ({ email, password }) =>
      request('/auth/login', {
        method: 'POST',
        body: { email, password },
        auth: false,
      }),

    register: ({ name, email, password, role, consent_confirmed }) =>
      request('/auth/register', {
        method: 'POST',
        body: { name, email, password, role, consent_confirmed },
        auth: false,
      }),

    getMe: () => request('/auth/me'),
    listClasses: () => request('/classes'),

    createClass: ({ name }) =>
      request('/classes', { method: 'POST', body: { name } }),

    joinClass: ({ join_code }) =>
      request('/classes/join', { method: 'POST', body: { join_code } }),

    getStudents: (classId) => request(`/classes/${classId}/students`),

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
      
    endSession: (sessionId) =>
      request(`/sessions/${sessionId}/end`, { method: 'POST' }),
  }
}
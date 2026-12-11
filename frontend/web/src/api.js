import { createApiClient } from '@shared/api/client.js'
import { mockAuthRequest } from '@shared/mocks/auth.js'

export const api = createApiClient({
  baseUrl: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1',
  getToken: () => localStorage.getItem('access_token'),
  onUnauthorized: () => {
    localStorage.removeItem('access_token')
    window.dispatchEvent(new Event('api-unauthorized'))
  },
  useMock: import.meta.env.DEV && import.meta.env.VITE_USE_MOCK === 'true',
  mockRequest: mockAuthRequest,
})

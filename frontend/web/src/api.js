import { createApiClient } from '@shared/api/client.js'
import { mockAuthRequest } from '@shared/mocks/auth.js'

export const api = createApiClient({
  baseUrl: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  getToken: () => localStorage.getItem('access_token'),
  useMock: import.meta.env.VITE_USE_MOCK !== 'false',
  mockRequest: mockAuthRequest,
})
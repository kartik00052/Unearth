import { client } from '../api/generated/client.gen'

const TOKEN_KEY = 'unearth_access_token'

export class ApiError extends Error {
  readonly code: string
  readonly status: number

  constructor(code: string, message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.status = status
  }
}

export function getAuthToken(): string | null {
  return window.localStorage.getItem(TOKEN_KEY)
}

export function setAuthToken(token: string | null): void {
  if (token) {
    window.localStorage.setItem(TOKEN_KEY, token)
  } else {
    window.localStorage.removeItem(TOKEN_KEY)
  }
}

export function parseApiError(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message
  }
  if (typeof error === 'object' && error !== null) {
    const candidate = error as { response?: { status?: number; body?: unknown }; message?: string }
    const body = candidate.response?.body
    if (typeof body === 'object' && body !== null) {
      const envelope = body as { error?: { code?: string; message?: string } }
      if (envelope.error?.message) {
        return envelope.error.message
      }
    }
    const detail = body as { detail?: unknown } | undefined
    if (typeof detail?.detail === 'string') {
      return detail.detail
    }
    if (candidate.message) {
      return candidate.message
    }
  }
  return 'The request failed. Check your connection and try again.'
}

export function initApiClient(): void {
  client.setConfig({
    baseUrl: import.meta.env.VITE_API_BASE_URL ?? '',
  })
  client.interceptors.request.use((request) => {
    const token = getAuthToken()
    if (token) {
      request.headers.set('Authorization', `Bearer ${token}`)
    }
    return request
  })
  client.interceptors.response.use(async (response) => {
    if (!response.ok) {
      const status = response.status
      let code = 'REQUEST_FAILED'
      let message = `Request failed with status ${status}`
      try {
        const payload: unknown = await response.clone().json()
        if (typeof payload === 'object' && payload !== null) {
          const envelope = payload as { error?: { code?: unknown; message?: unknown } }
          if (typeof envelope.error?.code === 'string') {
            code = envelope.error.code
          }
          if (typeof envelope.error?.message === 'string') {
            message = envelope.error.message
          }
        }
      } catch {}
      throw new ApiError(code, message, status)
    }
    return response
  })
}

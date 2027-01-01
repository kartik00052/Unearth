import { createContext, useCallback, useContext, useState, type ReactNode } from 'react'
import { loginApiV1AuthLoginPost, meApiV1MeGet } from '../api/generated'
import { getAuthToken, parseApiError, setAuthToken } from './apiClient'

export type Role = 'viewer' | 'reviewer' | 'admin'

export interface Session {
  email: string
  role: Role
  tenantId: string
}

interface AuthContextValue {
  session: Session | null
  token: string | null
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  refresh: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | null>(null)

function toRole(value: string): Role {
  if (value === 'admin' || value === 'reviewer' || value === 'viewer') {
    return value
  }
  return 'viewer'
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => getAuthToken())
  const [session, setSession] = useState<Session | null>(null)

  const refresh = useCallback(async () => {
    if (!getAuthToken()) {
      setSession(null)
      return
    }
    const result = await meApiV1MeGet()
    if (result.error) {
      setAuthToken(null)
      setToken(null)
      setSession(null)
      return
    }
    const data = result.data
    if (data) {
      const profile = data as { email?: string; role?: string; tenant_id?: string }
      setSession({
        email: profile.email ?? '',
        role: toRole(profile.role ?? 'viewer'),
        tenantId: profile.tenant_id ?? '',
      })
    }
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    const result = await loginApiV1AuthLoginPost({
      body: { email, password },
      throwOnError: true,
    })
    setAuthToken(result.data.access_token)
    setToken(result.data.access_token)
    setSession({ email, role: toRole(result.data.role), tenantId: result.data.tenant_id })
  }, [])

  const logout = useCallback(() => {
    setAuthToken(null)
    setToken(null)
    setSession(null)
  }, [])

  return (
    <AuthContext.Provider value={{ session, token, login, logout, refresh }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext)
  if (!value) {
    throw new Error('useAuth requires AuthProvider')
  }
  return value
}

export { parseApiError }

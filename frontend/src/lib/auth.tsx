import { useCallback, useState, type ReactNode } from 'react'
import { loginApiV1AuthLoginPost, meApiV1MeGet } from '../api/generated'
import { getAuthToken, setAuthToken } from './apiClient'
import { AuthContext, type Role, type Session } from './authSession'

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

  return <AuthContext.Provider value={{ session, token, login, logout, refresh }}>{children}</AuthContext.Provider>
}

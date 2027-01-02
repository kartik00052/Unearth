import { createContext, useContext } from 'react'
import { parseApiError } from './apiClient'

export type Role = 'viewer' | 'reviewer' | 'admin'

export interface Session {
  email: string
  role: Role
  tenantId: string
}

export interface AuthContextValue {
  session: Session | null
  token: string | null
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  refresh: () => Promise<void>
}

export const AuthContext = createContext<AuthContextValue | null>(null)

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext)
  if (!value) {
    throw new Error('useAuth requires AuthProvider')
  }
  return value
}

export { parseApiError }

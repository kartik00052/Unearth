import { useEffect, type ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router'
import { useAuth } from '../lib/authSession'

export function ProtectedRoute({ children }: { children: ReactNode }) {
  const { token, session, refresh } = useAuth()
  const location = useLocation()

  useEffect(() => {
    if (token && !session) {
      void refresh()
    }
  }, [token, session, refresh])

  if (!token) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />
  }
  return <>{children}</>
}

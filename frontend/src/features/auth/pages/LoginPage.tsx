import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { useLocation, useNavigate } from 'react-router'
import { parseApiError, useAuth } from '../../../lib/authSession'
import { loginSchema, type LoginValues } from '../schemas'

export function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [error, setError] = useState<string | null>(null)
  const [pending, setPending] = useState(false)
  const {
    register,
    handleSubmit,
    setError: setFieldError,
    formState: { errors },
  } = useForm<LoginValues>({
    defaultValues: { email: '', password: '' },
  })

  const onSubmit = handleSubmit(async (values) => {
    const parsed = loginSchema.safeParse(values)
    if (!parsed.success) {
      for (const issue of parsed.error.issues) {
        const key = issue.path[0]
        if (key === 'email' || key === 'password') {
          setFieldError(key, { message: issue.message })
        }
      }
      return
    }
    setError(null)
    setPending(true)
    try {
      await login(parsed.data.email, parsed.data.password)
      const from = (location.state as { from?: string } | null)?.from ?? '/app'
      navigate(from, { replace: true })
    } catch (cause) {
      setError(parseApiError(cause))
    } finally {
      setPending(false)
    }
  })

  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <form
        className="u-panel flex w-full max-w-md flex-col gap-4 p-6"
        onSubmit={onSubmit}
        noValidate
      >
        <div>
          <p className="u-label" style={{ color: 'var(--saffron-spark)' }}>
            Unearth
          </p>
          <h1 style={{ fontSize: 'var(--text-xl)', fontWeight: 400 }}>Sign in</h1>
          <p className="u-caption">Review decoded meanings and read-only tools.</p>
        </div>
        <div>
          <label className="u-label" htmlFor="email">
            Email
          </label>
          <input id="email" className="u-input mt-1" type="email" autoComplete="username" {...register('email')} />
          {errors.email ? (
            <p role="alert" style={{ color: 'var(--signal-red)' }}>
              {errors.email.message}
            </p>
          ) : null}
        </div>
        <div>
          <label className="u-label" htmlFor="password">
            Password
          </label>
          <input
            id="password"
            className="u-input mt-1"
            type="password"
            autoComplete="current-password"
            {...register('password')}
          />
          {errors.password ? (
            <p role="alert" style={{ color: 'var(--signal-red)' }}>
              {errors.password.message}
            </p>
          ) : null}
        </div>
        {error ? (
          <p role="alert" style={{ color: 'var(--signal-red)' }}>
            {error}
          </p>
        ) : null}
        <button type="submit" className="u-btn u-btn-primary" disabled={pending}>
          {pending ? 'Signing in' : 'Sign in'}
        </button>
      </form>
    </div>
  )
}

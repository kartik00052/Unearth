import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Link } from 'react-router'
import { EmptyState, ErrorState, LoadingSkeleton, PageHeader } from '../../../components/common/StateViews'
import { parseApiError, useAuth } from '../../../lib/authSession'
import { useSources } from '../hooks/useSources'
import { sourceSchema, type SourceValues } from '../schemas'

export function SourcesPage() {
  const { sources, create, profile } = useSources()
  const { session } = useAuth()
  const [formError, setFormError] = useState<string | null>(null)
  const [profileSourceId, setProfileSourceId] = useState<string | null>(null)
  const canWrite = session?.role === 'admin' || session?.role === 'reviewer'
  const {
    register,
    handleSubmit,
    setError: setFieldError,
    formState: { errors },
  } = useForm<SourceValues>({
    defaultValues: { name: '', kind: 'postgres', connection_ref: '' },
  })

  const onSubmit = handleSubmit(async (values) => {
    const parsed = sourceSchema.safeParse(values)
    if (!parsed.success) {
      for (const issue of parsed.error.issues) {
        const key = issue.path[0]
        if (key === 'name' || key === 'kind' || key === 'connection_ref') {
          setFieldError(key, { message: issue.message })
        }
      }
      return
    }
    setFormError(null)
    try {
      await create.mutateAsync(parsed.data)
    } catch (cause) {
      setFormError(parseApiError(cause))
    }
  })

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Sources"
        subtitle="Connected databases and uploaded files. All access is read-only."
        action={<Link to="/app/add-data" className="u-btn u-btn-primary">Add data</Link>}
      />
      {sources.isPending ? <LoadingSkeleton rows={4} /> : null}
      {sources.error ? (
        <ErrorState message={parseApiError(sources.error)} onRetry={() => void sources.refetch()} />
      ) : null}
      {sources.data && sources.data.items.length === 0 ? (
        <EmptyState message="No sources yet. Connect a database or drop a CSV." />
      ) : null}
      {sources.data && sources.data.items.length > 0 ? (
        <div className="u-panel overflow-x-auto">
          <table className="u-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Kind</th>
                <th>Connection reference</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {sources.data.items.map((source) => (
                <tr key={source.id}>
                  <td>{source.name}</td>
                  <td className="u-data">{source.kind}</td>
                  <td className="u-data">{source.connection_ref}</td>
                  <td>
                    <button
                      type="button"
                      className="u-btn"
                      disabled={!canWrite || profile.isPending}
                      onClick={() => {
                        setProfileSourceId(source.id)
                        profile.mutate(source.id, { onSettled: () => setProfileSourceId(null) })
                      }}
                    >
                      {profileSourceId === source.id ? 'Profiling' : 'Profile'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
      {profile.isError ? <ErrorState message={parseApiError(profile.error)} /> : null}

      {canWrite ? (
        <form className="u-panel flex flex-col gap-3 p-4" onSubmit={onSubmit} noValidate>
          <h2 style={{ fontSize: 'var(--text-md)', fontWeight: 400 }}>Connect a database</h2>
          <div className="grid gap-3 md:grid-cols-3">
            <div>
              <label className="u-label" htmlFor="source-name">Name</label>
              <input id="source-name" className="u-input mt-1" {...register('name')} />
              {errors.name ? <p role="alert" style={{ color: 'var(--signal-red)' }}>{errors.name.message}</p> : null}
            </div>
            <div>
              <label className="u-label" htmlFor="source-kind">Kind</label>
              <select id="source-kind" className="u-input mt-1" {...register('kind')}>
                <option value="postgres">postgres</option>
                <option value="csv">csv</option>
              </select>
              {errors.kind ? <p role="alert" style={{ color: 'var(--signal-red)' }}>{errors.kind.message}</p> : null}
            </div>
            <div>
              <label className="u-label" htmlFor="source-ref">Read-only connection reference</label>
              <input id="source-ref" className="u-input mt-1" {...register('connection_ref')} />
              {errors.connection_ref ? (
                <p role="alert" style={{ color: 'var(--signal-red)' }}>{errors.connection_ref.message}</p>
              ) : null}
            </div>
          </div>
          {formError ? <p role="alert" style={{ color: 'var(--signal-red)' }}>{formError}</p> : null}
          <button type="submit" className="u-btn u-btn-primary self-start" disabled={create.isPending}>
            {create.isPending ? 'Adding source' : 'Add source'}
          </button>
        </form>
      ) : null}
    </div>
  )
}

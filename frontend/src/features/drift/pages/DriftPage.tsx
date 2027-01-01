import { useEffect, useState } from 'react'
import { EmptyState, ErrorState, LoadingSkeleton, PageHeader, StatusTag } from '../../../components/common/StateViews'
import { parseApiError, useAuth } from '../../../lib/auth'
import { useOverview } from '../../../features/home/hooks/useOverview'
import { useReview } from '../../../features/review/hooks/useReview'
import { useDrift } from '../hooks/useDrift'

export function DriftPage() {
  const { sources, tools, contracts } = useOverview()
  const { check } = useDrift()
  const { approve, compile } = useReview(null)
  const { session } = useAuth()
  const canWrite = session?.role === 'admin' || session?.role === 'reviewer'
  const [sourceId, setSourceId] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)

  useEffect(() => {
    if (sourceId || !sources.data?.items.length) return
    const preferred = sources.data.items.find((s) => s.kind === 'postgres') ?? sources.data.items[0]
    if (preferred) setSourceId(preferred.id)
  }, [sourceId, sources.data])

  const runCheck = () => {
    if (!sourceId) return
    setActionError(null)
    check.mutate(sourceId, { onError: (cause) => setActionError(parseApiError(cause)) })
  }

  const pausedTools = tools.data?.items.filter((tool) => tool.status === 'unsafe') ?? []
  const approvedContract = contracts.data?.items.find((c) => c.status === 'approved')

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Drift"
        subtitle="Change detected against the last approved profile. Affected tools are paused until re-approved."
        action={
          <div className="flex flex-wrap items-center gap-2">
            <label className="u-label" htmlFor="drift-source">Source</label>
            <select
              id="drift-source"
              className="u-input"
              style={{ width: 'auto' }}
              value={sourceId ?? ''}
              onChange={(event) => setSourceId(event.target.value)}
            >
              {sources.data?.items.map((source) => (
                <option key={source.id} value={source.id}>{source.name}</option>
              ))}
            </select>
            <button
              type="button"
              className="u-btn u-btn-primary"
              disabled={!sourceId || check.isPending || !canWrite}
              onClick={runCheck}
            >
              {check.isPending ? 'Checking' : 'Check for drift'}
            </button>
          </div>
        }
      />
      {sources.isPending || tools.isPending || contracts.isPending ? <LoadingSkeleton rows={4} /> : null}
      {sources.error || tools.error || contracts.error ? (
        <ErrorState message="Could not load drift context. Check the API and retry." />
      ) : null}
      {actionError ? <ErrorState message={actionError} /> : null}
      {check.error ? <ErrorState message={parseApiError(check.error)} /> : null}

      {check.data ? (
        <section className="u-panel p-4" aria-live="polite">
          <h2 style={{ fontSize: 'var(--text-md)', fontWeight: 400 }}>
            {check.data.has_drift ? 'Change detected' : 'No drift detected'}
          </h2>
          {check.data.events.length === 0 ? (
            <p className="u-caption mt-2">The current profile matches the last approved snapshot.</p>
          ) : (
            <ol className="mt-3 flex flex-col gap-2 border-l" style={{ borderColor: 'var(--rule)' }}>
              {check.data.events.map((event) => (
                <li key={event.id} className="pl-4">
                  <span className="u-label" style={{ color: 'var(--saffron-spark)' }}>{event.kind}</span>
                  <p className="u-data">{event.object_ref}</p>
                  <p className="u-caption">{event.detail}</p>
                </li>
              ))}
            </ol>
          )}
        </section>
      ) : null}

      {pausedTools.length > 0 ? (
        <section className="u-panel p-4" aria-label="Affected tools">
          <h2 style={{ fontSize: 'var(--text-md)', fontWeight: 400 }}>Affected tools</h2>
          <ul className="mt-3 flex flex-col gap-2">
            {pausedTools.map((tool) => (
              <li key={tool.id} className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <span className="u-data">{tool.name}</span>
                  <StatusTag kind="unsafe" />
                </div>
                {approvedContract && canWrite ? (
                  <button
                    type="button"
                    className="u-btn"
                    disabled={approve.isPending || compile.isPending}
                    onClick={() => {
                      approve.mutate(approvedContract.id, {
                        onSuccess: () => compile.mutate(approvedContract.id),
                        onError: (cause) => setActionError(parseApiError(cause)),
                      })
                    }}
                  >
                    Re-approve and compile
                  </button>
                ) : null}
              </li>
            ))}
          </ul>
        </section>
      ) : (
        <EmptyState message="No paused tools. Run a drift check to compare the current profile." />
      )}
    </div>
  )
}

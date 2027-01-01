import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { EmptyState, ErrorState, LoadingSkeleton, PageHeader } from '../../../components/common/StateViews'
import { parseApiError } from '../../../lib/auth'
import { Sparkline } from '../components/Sparkline'
import { useProfile } from '../hooks/useProfile'

export function ProfilePage() {
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const { sources, profile } = useProfile(selectedId)

  useEffect(() => {
    if (selectedId || !sources.data) return
    const preferred = sources.data.items.find((s) => s.kind === 'postgres') ?? sources.data.items[0]
    if (preferred) setSelectedId(preferred.id)
  }, [selectedId, sources.data])

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Profile"
        subtitle="Measured column facts. No meanings until a contract is approved."
        action={
          <div className="flex items-center gap-2">
            <label className="u-label" htmlFor="profile-source">Source</label>
            <select
              id="profile-source"
              className="u-input"
              style={{ width: 'auto' }}
              value={selectedId ?? ''}
              onChange={(event) => setSelectedId(event.target.value)}
            >
              {sources.data?.items.map((source) => (
                <option key={source.id} value={source.id}>{source.name}</option>
              ))}
            </select>
            <Link to="/app/review" className="u-btn u-btn-primary">Decode</Link>
          </div>
        }
      />
      {sources.isPending || profile.isPending ? <LoadingSkeleton rows={8} /> : null}
      {sources.error ? <ErrorState message={parseApiError(sources.error)} onRetry={() => void sources.refetch()} /> : null}
      {profile.error ? <ErrorState message={parseApiError(profile.error)} onRetry={() => void profile.refetch()} /> : null}
      {profile.data && profile.data.columns.length === 0 ? (
        <EmptyState message="No profile yet. Run Profile on a source to measure its columns." />
      ) : null}
      {profile.data && profile.data.columns.length > 0 ? (
        <>
          <div className="u-panel overflow-x-auto">
            <table className="u-table">
              <thead>
                <tr>
                  <th>Column</th>
                  <th>Type</th>
                  <th>Null rate</th>
                  <th>Distinct</th>
                  <th>Distribution</th>
                  <th>PII</th>
                </tr>
              </thead>
              <tbody>
                {profile.data.columns.map((column) => {
                  const key = `${column.table_name}.${column.column_name}`
                  return (
                    <tr key={key}>
                      <td className="u-data">{key}</td>
                      <td className="u-data">{column.data_type}</td>
                      <td>
                        <span className="inline-flex items-center gap-2">
                          <span
                            aria-hidden="true"
                            className="inline-block"
                            style={{
                              width: 'var(--space-6)',
                              height: 'var(--space-1)',
                              background: 'var(--rule)',
                            }}
                          >
                            <span
                              className="block"
                              style={{
                                width: `${Math.round(column.null_rate * 100)}%`,
                                height: '100%',
                                background: 'var(--saffron-spark)',
                              }}
                            />
                          </span>
                          <span>{(column.null_rate * 100).toFixed(1)}%</span>
                        </span>
                      </td>
                      <td>{column.distinct_count}</td>
                      <td><Sparkline values={column.histogram ?? []} /></td>
                      <td>
                        {column.pii_types && column.pii_types.length > 0 ? (
                          <span style={{ color: 'var(--saffron-spark)' }}>
                            ◆ {column.pii_types.join(', ')}
                          </span>
                        ) : (
                          <span className="u-muted">—</span>
                        )}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
          <section className="u-panel p-4" aria-label="Relationship suggestions">
            <h2 style={{ fontSize: 'var(--text-md)', fontWeight: 400 }}>
              Relationship suggestions
            </h2>
            <p className="u-caption">Value-overlap evidence, presented as suggestions.</p>
            {profile.data.relationships.length === 0 ? (
              <p className="u-muted mt-3">No candidate relationships found.</p>
            ) : (
              <ul className="mt-3 flex flex-col gap-2">
                {profile.data.relationships.map((rel) => (
                  <li key={`${rel.from_table}.${rel.from_column}-${rel.to_table}.${rel.to_column}`}>
                    <span className="u-data">{`${rel.from_table}.${rel.from_column} -> ${rel.to_table}.${rel.to_column}`}</span>
                    <span className="u-caption"> {(rel.overlap_ratio * 100).toFixed(1)}% overlap. {rel.evidence}</span>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </>
      ) : null}
    </div>
  )
}

import { useState } from 'react'
import { EmptyState, ErrorState, LoadingSkeleton, PageHeader } from '../../../components/common/StateViews'
import { useQuery } from '@tanstack/react-query'
import { listAuditApiV1AuditGet } from '../../../api/generated'
import { parseApiError } from '../../../lib/authSession'

export function AuditPage() {
  const [offset, setOffset] = useState(0)
  const audit = useQuery({
    queryKey: ['audit', offset],
    queryFn: async () => {
      const result = await listAuditApiV1AuditGet({ query: { offset, limit: 25 } })
      if (result.error) throw result.error
      return result.data
    },
  })

  return (
    <div className="flex flex-col gap-4">
      <PageHeader title="Audit" subtitle="Metadata-only records. Customer values are never stored." />
      {audit.isPending ? <LoadingSkeleton rows={6} /> : null}
      {audit.error ? <ErrorState message={parseApiError(audit.error)} onRetry={() => void audit.refetch()} /> : null}
      {audit.data && audit.data.items.length === 0 ? (
        <EmptyState message="No audit records yet." />
      ) : null}
      {audit.data && audit.data.items.length > 0 ? (
        <>
          <div className="u-panel overflow-x-auto">
            <table className="u-table">
              <thead>
                <tr>
                  <th>When</th>
                  <th>Actor</th>
                  <th>Action</th>
                  <th>Object</th>
                  <th>Outcome</th>
                </tr>
              </thead>
              <tbody>
                {audit.data.items.map((item, index) => (
                  <tr key={index}>
                    <td className="u-data">{String(item.created_at ?? '')}</td>
                    <td className="u-data">{String(item.actor_id ?? '')}</td>
                    <td className="u-data">{String(item.action ?? '')}</td>
                    <td className="u-data">{String(item.object_id ?? '')}</td>
                    <td>{String(item.outcome ?? '')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="flex items-center gap-3">
            <button type="button" className="u-btn" disabled={offset === 0} onClick={() => setOffset((v) => Math.max(0, v - 25))}>
              Previous
            </button>
            <span className="u-caption">{`${audit.data.total} records`}</span>
            <button
              type="button"
              className="u-btn"
              disabled={offset + 25 >= audit.data.total}
              onClick={() => setOffset((v) => v + 25)}
            >
              Next
            </button>
          </div>
        </>
      ) : null}
    </div>
  )
}

import { Link } from 'react-router'
import { EmptyState, ErrorState, LoadingSkeleton, PageHeader, StatusTag } from '../../../components/common/StateViews'
import { useOverview } from '../hooks/useOverview'

export function HomePage() {
  const { sources, contracts, tools } = useOverview()
  const loading = sources.isPending || contracts.isPending || tools.isPending
  const error = sources.error ?? contracts.error ?? tools.error

  const draft = contracts.data?.items.find((c) => c.status === 'draft')
  const lowConfidence = draft?.fields
    .filter((field) => field.confidence < 0.7)
    .sort((a, b) => a.confidence - b.confidence)[0]
  const pausedTools = tools.data?.items.filter((tool) => tool.status === 'unsafe') ?? []

  return (
    <div className="flex flex-col gap-4">
      <PageHeader title="Needs your review" subtitle="What needs a human now, ordered by risk." />
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorState message="Could not load the review queue. Check the API and retry." onRetry={() => { void sources.refetch(); void contracts.refetch(); void tools.refetch() }} /> : null}
      {!loading && !error ? (
        (sources.data?.items.length ?? 0) === 0 ? (
          <EmptyState
            message="No sources yet. Connect a database or drop a CSV."
            action={<Link to="/app/add-data" className="u-btn u-btn-primary">Add data</Link>}
          />
        ) : (
          <div className="u-panel divide-y" style={{ borderColor: 'var(--rule)' }}>
            {lowConfidence ? (
              <div className="flex flex-wrap items-center justify-between gap-3 p-4">
                <div className="flex flex-col gap-1">
                  <StatusTag kind="attention" label="Low confidence" />
                  <span className="u-data">{`${lowConfidence.table_name}.${lowConfidence.column_name}`}</span>
                  <span className="u-caption">{lowConfidence.meaning}</span>
                </div>
                <Link to="/app/review" className="u-btn">Review</Link>
              </div>
            ) : null}
            {pausedTools.map((tool) => (
              <div key={tool.id} className="flex flex-wrap items-center justify-between gap-3 p-4">
                <div className="flex flex-col gap-1">
                  <StatusTag kind="unsafe" />
                  <span className="u-data">{tool.name}</span>
                  <span className="u-caption">Data changed since approval.</span>
                </div>
                <Link to="/app/drift" className="u-btn">Inspect</Link>
              </div>
            ))}
            {!lowConfidence && pausedTools.length === 0 ? (
              <div className="p-4">
                <p className="u-caption">No low-confidence meanings or paused tools. Review the profile to check evidence.</p>
                <Link to="/app/profile" className="u-btn mt-3">Open profile</Link>
              </div>
            ) : null}
          </div>
        )
      ) : null}
    </div>
  )
}

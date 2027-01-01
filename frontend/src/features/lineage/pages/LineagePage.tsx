import { EmptyState, PageHeader } from '../../../components/common/StateViews'

export function LineagePage() {
  return (
    <div className="flex flex-col gap-4">
      <PageHeader title="Lineage" subtitle="Directed graph from source columns to concepts, tools, and policies." />
      <EmptyState message="Lineage graph is not available in this vertical slice. Use Profile and Drift to inspect column evidence and tool impact." />
    </div>
  )
}

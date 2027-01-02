import { useState } from 'react'
import { EmptyState, ErrorState, LoadingSkeleton, PageHeader, StatusTag } from '../../../components/common/StateViews'
import { parseApiError, useAuth } from '../../../lib/authSession'
import { useTools } from '../hooks/useTools'

export function ToolsPage() {
  const { tools, execute } = useTools()
  const { session } = useAuth()
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [keyFilter, setKeyFilter] = useState('')
  const [limit, setLimit] = useState('10')
  const [copied, setCopied] = useState(false)

  const selected = tools.data?.items.find((tool) => tool.id === selectedId) ?? tools.data?.items[0]
  const baseUrl = import.meta.env.VITE_API_BASE_URL || window.location.origin
  const mcpSnippet = JSON.stringify(
    {
      mcpServers: {
        unearth: {
          url: `${baseUrl.replace(/\/$/, '')}/mcp`,
          headers: { Authorization: 'Bearer <token>' },
        },
      },
    },
    null,
    2,
  )

  const runTool = () => {
    if (!selected) return
    const params: Record<string, unknown> = { limit: Number(limit) || 10 }
    if (keyFilter.trim()) params.key = keyFilter.trim()
    execute.mutate({ toolId: selected.id, params })
  }

  return (
    <div className="flex flex-col gap-4">
      <PageHeader title="Tools" subtitle="Typed, parameterised, read-only operations compiled from an approved contract." />
      {tools.isPending ? <LoadingSkeleton rows={5} /> : null}
      {tools.error ? <ErrorState message={parseApiError(tools.error)} onRetry={() => void tools.refetch()} /> : null}
      {tools.data && tools.data.items.length === 0 ? (
        <EmptyState message="No tools yet. Approve a data contract and compile its tools." />
      ) : null}
      {tools.data && tools.data.items.length > 0 ? (
        <div className="grid gap-4 lg:grid-cols-[minmax(260px,1fr)_minmax(0,2fr)]">
          <ul className="u-panel flex flex-col divide-y" style={{ borderColor: 'var(--rule)' }}>
            {tools.data.items.map((tool) => (
              <li key={tool.id}>
                <button
                  type="button"
                  className="u-btn w-full justify-between"
                  style={{ borderColor: selected?.id === tool.id ? 'var(--saffron-spark)' : 'transparent' }}
                  onClick={() => setSelectedId(tool.id)}
                >
                  <span className="u-data">{tool.name}</span>
                  <StatusTag
                    kind={tool.status === 'approved' ? 'approved' : tool.status === 'unsafe' ? 'unsafe' : 'draft'}
                    label={tool.status === 'unsafe' ? 'Paused (data changed)' : tool.status}
                  />
                </button>
              </li>
            ))}
          </ul>
          {selected ? (
            <div className="flex flex-col gap-4">
              <section className="u-panel p-4">
                <h2 className="u-data" style={{ fontSize: 'var(--text-md)', fontWeight: 400 }}>{selected.name}</h2>
                <p className="u-caption mt-1">{selected.description}</p>
                <p className="u-label mt-4">Generated SQL template</p>
                <pre className="u-data mt-2 overflow-x-auto p-3" style={{ background: 'var(--void)', border: '1px solid var(--rule)' }}>
                  {selected.sql_template}
                </pre>
                <p className="u-label mt-4">MCP client configuration</p>
                <pre className="u-data mt-2 overflow-x-auto p-3" style={{ background: 'var(--void)', border: '1px solid var(--rule)' }}>
                  {mcpSnippet}
                </pre>
                <button
                  type="button"
                  className="u-btn mt-2"
                  onClick={() => {
                    void navigator.clipboard.writeText(mcpSnippet)
                    setCopied(true)
                    window.setTimeout(() => setCopied(false), 200)
                  }}
                >
                  {copied ? 'Copied' : 'Copy MCP config'}
                </button>
              </section>
              <section className="u-panel p-4" aria-label="Try it console">
                <h2 style={{ fontSize: 'var(--text-md)', fontWeight: 400 }}>Try it</h2>
                <p className="u-caption">Runs as {session?.role ?? 'viewer'} with compiled policy checks.</p>
                <div className="mt-3 flex flex-wrap gap-3">
                  <div>
                    <label className="u-label" htmlFor="try-key">Key filter</label>
                    <input id="try-key" className="u-input mt-1" value={keyFilter} onChange={(e) => setKeyFilter(e.target.value)} />
                  </div>
                  <div>
                    <label className="u-label" htmlFor="try-limit">Limit</label>
                    <input id="try-limit" className="u-input mt-1" type="number" min={1} max={200} value={limit} onChange={(e) => setLimit(e.target.value)} />
                  </div>
                </div>
                <button
                  type="button"
                  className="u-btn u-btn-primary mt-3"
                  disabled={execute.isPending || selected.status === 'unsafe'}
                  onClick={runTool}
                >
                  {execute.isPending ? 'Running' : 'Run tool'}
                </button>
                {execute.error ? <ErrorState message={parseApiError(execute.error)} /> : null}
                {execute.data ? (
                  <div className="mt-4" aria-live="polite">
                    <p className="u-caption">
                      {`${execute.data.row_count} rows. Policy: ${execute.data.policy_refs[0] ?? 'default-deny'}. Masked: ${execute.data.masked_columns.join(', ') || 'none'}`}
                    </p>
                    <div className="mt-2 overflow-x-auto">
                      <table className="u-table">
                        <thead>
                          <tr>
                            {Object.keys(execute.data.rows[0] ?? {}).map((column) => (
                              <th key={column}>{column}</th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {execute.data.rows.map((row, index) => (
                            <tr key={index}>
                              {Object.values(row).map((value, cellIndex) => (
                                <td key={cellIndex} className="u-data">
                                  {typeof value === 'object' ? JSON.stringify(value) : String(value ?? '')}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                ) : null}
              </section>
            </div>
          ) : null}
        </div>
      ) : null}
    </div>
  )
}

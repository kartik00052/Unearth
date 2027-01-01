import { Link, useLocation } from 'react-router'
import { useOverview } from '../../features/home/hooks/useOverview'

const STAGES = [
  { step: 1, label: 'Profile', to: '/app/profile' },
  { step: 2, label: 'Meaning', to: '/app/review' },
  { step: 3, label: 'Tools', to: '/app/tools' },
  { step: 4, label: 'Policy', to: '/app/policies' },
  { step: 5, label: 'Evals', to: '/app/tools' },
  { step: 6, label: 'Drift', to: '/app/drift' },
]

export function ContextBar({ onOpenPalette }: { onOpenPalette: () => void }) {
  const location = useLocation()
  const { sources, contracts, tools } = useOverview()

  const sourceName = sources.data?.items[0]?.name ?? 'No source selected'
  const ready: Record<number, boolean> = {
    1: (sources.data?.items.length ?? 0) > 0,
    2: (contracts.data?.items.length ?? 0) > 0,
    3: (tools.data?.items.length ?? 0) > 0,
    4: (contracts.data?.items.length ?? 0) > 0,
    5: (tools.data?.items.length ?? 0) > 0,
    6: (tools.data?.items.length ?? 0) > 0,
  }

  return (
    <div
      className="u-hairline flex flex-wrap items-center justify-between gap-3 px-4 py-2"
      style={{ background: 'var(--panel)' }}
    >
      <div className="flex items-center gap-3">
        <span className="u-label" style={{ color: 'var(--saffron-spark)' }}>
          Source
        </span>
        <span className="u-data" style={{ color: 'var(--bone-white)' }}>
          {sourceName}
        </span>
      </div>
      <ol className="flex flex-wrap items-center gap-3" aria-label="Pipeline stages">
        {STAGES.map(({ step, label, to }) => {
          const active = location.pathname === to
          const state = ready[step] ? '●' : '○'
          const color = active
            ? 'var(--saffron-spark)'
            : ready[step]
              ? 'var(--deep-verdant)'
              : 'var(--ash-gray)'
          return (
            <li key={step}>
              <Link
                to={to}
                className="inline-flex items-center gap-1"
                style={{ color, fontSize: 'var(--text-sm)' }}
                aria-current={active ? 'page' : undefined}
              >
                <span aria-hidden="true">{state}</span>
                <span className="u-data">{step}</span>
                <span>{label}</span>
              </Link>
            </li>
          )
        })}
      </ol>
      <button type="button" className="u-btn" onClick={onOpenPalette} title="Ctrl/Cmd+K">
        Command palette
      </button>
    </div>
  )
}

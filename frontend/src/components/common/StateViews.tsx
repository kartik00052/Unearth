import type { ReactNode } from 'react'
import { AlertCircle } from 'lucide-react'

export function PageHeader({
  title,
  action,
  subtitle,
}: {
  title: string
  action?: ReactNode
  subtitle?: string
}) {
  return (
    <header className="u-hairline flex flex-wrap items-end justify-between gap-3 pb-3">
      <div>
        <h1 style={{ fontSize: 'var(--text-xl)', fontWeight: 400, lineHeight: 1.15 }}>{title}</h1>
        {subtitle ? <p className="u-caption mt-1">{subtitle}</p> : null}
      </div>
      {action}
    </header>
  )
}

export function LoadingSkeleton({ rows = 6 }: { rows?: number }) {
  return (
    <div role="status" aria-label="Loading" className="flex flex-col gap-2 py-3">
      {Array.from({ length: rows }, (_, index) => (
        <div key={index} className="u-skeleton" style={{ height: 'var(--space-4)' }} />
      ))}
      <span className="sr-only">Loading data</span>
    </div>
  )
}

export function EmptyState({ message, action }: { message: string; action?: ReactNode }) {
  return (
    <div className="u-panel flex flex-col items-start gap-3 p-6" aria-live="polite">
      <p style={{ fontSize: 'var(--text-md)', fontWeight: 400 }}>{message}</p>
      {action}
    </div>
  )
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div
      role="alert"
      className="u-panel flex flex-wrap items-center gap-3 p-6"
      style={{ borderColor: 'var(--signal-red)' }}
    >
      <AlertCircle size={18} color="var(--signal-red)" aria-hidden="true" />
      <span style={{ color: 'var(--signal-red)' }}>{message}</span>
      {onRetry ? (
        <button type="button" className="u-btn" onClick={onRetry}>
          Retry
        </button>
      ) : null}
    </div>
  )
}

export type StatusKind = 'approved' | 'draft' | 'unsafe' | 'attention' | 'neutral'

const STATUS_STYLE: Record<StatusKind, { color: string; shape: string; label: string }> = {
  approved: { color: 'var(--deep-verdant)', shape: '●', label: 'Approved' },
  draft: { color: 'var(--silver-mist)', shape: '○', label: 'Draft' },
  unsafe: { color: 'var(--signal-red)', shape: '▲', label: 'Paused (data changed)' },
  attention: { color: 'var(--saffron-spark)', shape: '◆', label: 'Needs attention' },
  neutral: { color: 'var(--ash-gray)', shape: '□', label: 'Recorded' },
}

export function StatusTag({ kind, label }: { kind: StatusKind; label?: string }) {
  const style = STATUS_STYLE[kind]
  return (
    <span className="inline-flex items-center gap-1" style={{ color: style.color }}>
      <span aria-hidden="true">{style.shape}</span>
      <span>{label ?? style.label}</span>
    </span>
  )
}

export function ConfidenceStrip({ value }: { value: number }) {
  const clamped = Math.min(1, Math.max(0, value))
  const filled = Math.max(1, Math.round(clamped * 5))
  const color =
    clamped < 0.4 ? 'var(--signal-red)' : clamped < 0.7 ? 'var(--saffron-spark)' : 'var(--deep-verdant)'
  const label = clamped < 0.4 ? 'Low' : clamped < 0.7 ? 'Medium' : 'High'
  return (
    <span className="inline-flex items-center gap-2">
      <span aria-hidden="true" className="inline-flex gap-1">
        {Array.from({ length: 5 }, (_, index) => (
          <span
            key={index}
            style={{
              width: 'var(--space-1)',
              height: 'var(--space-2)',
              background: index < filled ? color : 'var(--rule)',
            }}
          />
        ))}
      </span>
      <span style={{ color }}>{`${clamped.toFixed(2)} ${label}`}</span>
    </span>
  )
}


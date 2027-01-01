import { useEffect, useMemo, useState, type KeyboardEvent } from 'react'
import { Link } from 'react-router'
import {
  ConfidenceStrip,
  EmptyState,
  ErrorState,
  LoadingSkeleton,
  PageHeader,
  StatusTag,
} from '../../../components/common/StateViews'
import { parseApiError, useAuth } from '../../../lib/auth'
import { evidenceForField, useReview } from '../hooks/useReview'

export function ReviewPage() {
  const { contracts, profile, propose, editField, approve, compile } = useReview(null)
  const { session } = useAuth()
  const canWrite = session?.role === 'admin' || session?.role === 'reviewer'
  const [selectedIndex, setSelectedIndex] = useState(0)
  const [editing, setEditing] = useState(false)
  const [meaningDraft, setMeaningDraft] = useState('')
  const [showShortcuts, setShowShortcuts] = useState(false)
  const [resolved, setResolved] = useState(false)
  const [actionError, setActionError] = useState<string | null>(null)

  const contract = useMemo(() => {
    const items = contracts.data?.items ?? []
    return items.find((c) => c.status === 'draft') ?? items[0] ?? null
  }, [contracts.data])

  const fields = useMemo(
    () => [...(contract?.fields ?? [])].sort((a, b) => a.confidence - b.confidence),
    [contract],
  )

  useEffect(() => {
    if (selectedIndex >= fields.length) {
      setSelectedIndex(0)
    }
  }, [fields.length, selectedIndex])

  const field = fields[selectedIndex]
  const evidence = field ? evidenceForField(field, profile.data?.columns ?? []) : []

  const activate = (action: 'approve' | 'propose' | 'compile') => {
    if (!contract || !canWrite) return
    setActionError(null)
    if (action === 'propose') {
      propose.mutate(contract.source_id, {
        onError: (cause) => setActionError(parseApiError(cause)),
      })
    } else if (action === 'approve') {
      approve.mutate(contract.id, {
        onSuccess: () => {
          setResolved(true)
          window.setTimeout(() => setResolved(false), 250)
        },
        onError: (cause) => setActionError(parseApiError(cause)),
      })
    } else {
      compile.mutate(contract.id, {
        onError: (cause) => setActionError(parseApiError(cause)),
      })
    }
  }

  const saveMeaning = () => {
    if (!contract || !field || !meaningDraft.trim()) return
    setActionError(null)
    editField.mutate(
      { contractId: contract.id, fieldId: field.id, meaning: meaningDraft.trim() },
      {
        onSuccess: () => setEditing(false),
        onError: (cause) => setActionError(parseApiError(cause)),
      },
    )
  }

  const onKeyDown = (event: KeyboardEvent<HTMLElement>) => {
    if (editing || event.metaKey || event.ctrlKey || event.altKey) return
    const key = event.key.toLowerCase()
    if (key === 'j') {
      event.preventDefault()
      setSelectedIndex((index) => Math.min(index + 1, fields.length - 1))
    } else if (key === 'k') {
      event.preventDefault()
      setSelectedIndex((index) => Math.max(index - 1, 0))
    } else if (key === 'a') {
      event.preventDefault()
      activate('approve')
    } else if (key === 'e') {
      event.preventDefault()
      setMeaningDraft(field?.meaning ?? '')
      setEditing(true)
    } else if (key === 'x') {
      event.preventDefault()
      setShowShortcuts((value) => !value)
    } else if (key === '?') {
      event.preventDefault()
      setShowShortcuts((value) => !value)
    }
  }

  return (
    <div className="flex flex-col gap-4" tabIndex={-1} onKeyDown={onKeyDown}>
      <PageHeader
        title="Decode"
        subtitle="Raw identifiers on the left. Plain-language meaning and evidence on the right."
        action={
          <div className="flex flex-wrap items-center gap-2">
            {contract ? <StatusTag kind={contract.status === 'approved' ? 'approved' : 'draft'} label={contract.status} /> : null}
            {contract && canWrite ? (
              <button type="button" className="u-btn" disabled={propose.isPending} onClick={() => activate('propose')}>
                Propose meanings
              </button>
            ) : null}
            {contract?.status === 'draft' && canWrite ? (
              <button type="button" className="u-btn u-btn-primary" disabled={approve.isPending} onClick={() => activate('approve')}>
                Approve meaning
              </button>
            ) : null}
            {contract?.status === 'approved' && canWrite ? (
              <button type="button" className="u-btn" disabled={compile.isPending} onClick={() => activate('compile')}>
                Compile tools
              </button>
            ) : null}
            <Link to="/app/tools" className="u-btn">Tools</Link>
          </div>
        }
      />
      <p className="u-caption">
        {fields.length > 0
          ? `Queue ${selectedIndex + 1} of ${fields.length}. J/K move, A approve, E edit, ? shortcuts.`
          : 'No proposed meanings yet.'}
      </p>
      {showShortcuts ? (
        <div className="u-panel p-3" role="note">
          <p className="u-label">Shortcuts</p>
          <p className="u-caption mt-1">J next, K previous, A approve meaning, E edit meaning, X or ? toggle shortcuts.</p>
        </div>
      ) : null}
      {contracts.isPending || profile.isPending ? <LoadingSkeleton rows={5} /> : null}
      {contracts.error ? <ErrorState message={parseApiError(contracts.error)} onRetry={() => void contracts.refetch()} /> : null}
      {actionError ? <ErrorState message={actionError} /> : null}
      {!contracts.isPending && !contract ? (
        <EmptyState
          message="No data contract yet. Propose meanings from a profiled source."
          action={<Link to="/app/profile" className="u-btn u-btn-primary">Open profile</Link>}
        />
      ) : null}
      {field ? (
        <article className="u-panel grid gap-6 p-6 md:grid-cols-2" aria-label="Decode column">
          <section>
            <p className="u-label" style={{ color: 'var(--ash-gray)' }}>Raw layer</p>
            <p className="u-data mt-3" style={{ fontSize: 'var(--text-md)' }}>
              {`${field.table_name}.${field.column_name}`}
            </p>
            <dl className="mt-4 flex flex-col gap-2">
              <dt className="u-label" style={{ color: 'var(--ash-gray)' }}>Evidence</dt>
              {evidence.length === 0 ? (
                <dd className="u-caption">No profile facts available for this column.</dd>
              ) : (
                evidence.map((item, index) => (
                  <dd key={index} className="u-caption">{item}</dd>
                ))
              )}
            </dl>
          </section>
          <section>
            <p className="u-label" style={{ color: 'var(--saffron-spark)' }}>Meaning layer</p>
            {editing ? (
              <div className="mt-3 flex flex-col gap-2">
                <label className="u-label" htmlFor="meaning-editor">Meaning</label>
                <input
                  id="meaning-editor"
                  className="u-input"
                  value={meaningDraft}
                  onChange={(event) => setMeaningDraft(event.target.value)}
                  autoFocus
                />
                <div className="flex gap-2">
                  <button type="button" className="u-btn u-btn-primary" disabled={editField.isPending} onClick={saveMeaning}>
                    Save meaning
                  </button>
                  <button type="button" className="u-btn" onClick={() => setEditing(false)}>
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <p
                className={`mt-3 ${resolved ? 'u-approve-resolve' : ''}`}
                style={{ fontSize: 'var(--text-lg)', fontWeight: 400 }}
              >
                {field.meaning}
              </p>
            )}
            <div className="mt-4">
              <ConfidenceStrip value={field.confidence} />
            </div>
            {canWrite && !editing ? (
              <button
                type="button"
                className="u-btn mt-4"
                onClick={() => {
                  setMeaningDraft(field.meaning)
                  setEditing(true)
                }}
              >
                Edit meaning
              </button>
            ) : null}
          </section>
        </article>
      ) : null}
    </div>
  )
}

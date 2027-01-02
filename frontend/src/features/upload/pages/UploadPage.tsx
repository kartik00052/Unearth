import { useState, type DragEvent } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Link, useNavigate } from 'react-router'
import { Upload } from 'lucide-react'
import { uploadCsvApiV1UploadsPost } from '../../../api/generated'
import { EmptyState, ErrorState, PageHeader } from '../../../components/common/StateViews'
import { parseApiError, useAuth } from '../../../lib/authSession'
import type { UploadResponse } from '../../../api/generated'

export function UploadPage() {
  const [dragging, setDragging] = useState(false)
  const [pending, setPending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<UploadResponse | null>(null)
  const queryClient = useQueryClient()
  const navigate = useNavigate()
  const { session } = useAuth()
  const canWrite = session?.role === 'admin' || session?.role === 'reviewer'

  const upload = async (file: File) => {
    setError(null)
    setPending(true)
    try {
      const response = await uploadCsvApiV1UploadsPost({
        body: { file },
        throwOnError: true,
      })
      setResult(response.data)
      await queryClient.invalidateQueries({ queryKey: ['sources'] })
      await queryClient.invalidateQueries({ queryKey: ['profile'] })
    } catch (cause) {
      setError(parseApiError(cause))
    } finally {
      setPending(false)
    }
  }

  const onDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setDragging(false)
    const file = event.dataTransfer.files[0]
    if (file) void upload(file)
  }

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Add data"
        subtitle="Drop a CSV to profile it, or connect a read-only database."
        action={<Link to="/app/profile" className="u-btn">Open profile</Link>}
      />
      <div
        className="u-panel flex flex-col items-start gap-3 p-6"
        style={{ borderColor: dragging ? 'var(--saffron-spark)' : 'var(--rule)' }}
        onDragOver={(event) => {
          event.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
      >
        <Upload size={24} aria-hidden="true" style={{ color: 'var(--saffron-spark)' }} />
        <p style={{ fontSize: 'var(--text-md)' }}>Drop CSV / Excel here</p>
        <p className="u-caption">Maximum 25 MB. Encoding and delimiter are detected by the backend.</p>
        <label className="u-btn u-btn-primary" htmlFor="csv-file">
          Choose a CSV
        </label>
        <input
          id="csv-file"
          type="file"
          accept=".csv,text/csv"
          className="sr-only"
          disabled={!canWrite || pending}
          onChange={(event) => {
            const file = event.target.files?.[0]
            if (file) void upload(file)
            event.target.value = ''
          }}
        />
        {pending ? <p role="status" aria-live="polite">Uploading and profiling selected file</p> : null}
        {!canWrite ? <p className="u-caption">Your role can read sources but cannot upload files.</p> : null}
      </div>
      {error ? <ErrorState message={error} /> : null}
      {result ? (
        <div className="u-panel flex flex-wrap items-center justify-between gap-3 p-4" aria-live="polite">
          <div>
            <p className="u-data">{result.filename}</p>
            <p className="u-caption">{`${result.column_count} columns detected in ${result.tables.join(', ')}`}</p>
          </div>
          <button type="button" className="u-btn" onClick={() => navigate('/app/profile')}>
            Review profile
          </button>
        </div>
      ) : null}
      {!pending && !error && !result ? (
        <EmptyState message="No upload in progress. Drop a CSV to see measured column statistics." />
      ) : null}
    </div>
  )
}

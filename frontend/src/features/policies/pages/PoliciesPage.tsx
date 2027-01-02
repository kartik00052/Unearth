import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { EmptyState, ErrorState, LoadingSkeleton, PageHeader } from '../../../components/common/StateViews'
import { parseApiError, useAuth } from '../../../lib/authSession'
import { useTools } from '../../../features/tools/hooks/useTools'
import { usePolicies } from '../hooks/usePolicies'
import { policySchema, type PolicyValues } from '../schemas'

const ROLES = ['viewer', 'reviewer', 'admin'] as const
const EFFECT_STYLE = {
  allow: { color: 'var(--deep-verdant)', shape: '●', label: 'Allow' },
  mask: { color: 'var(--saffron-spark)', shape: '◆', label: 'Mask' },
  deny: { color: 'var(--signal-red)', shape: '▲', label: 'Deny' },
}

export function PoliciesPage() {
  const { policies, add } = usePolicies()
  const { tools, execute } = useTools()
  const { session } = useAuth()
  const [formError, setFormError] = useState<string | null>(null)
  const {
    register,
    handleSubmit,
    setError: setFieldError,
    formState: { errors },
  } = useForm<PolicyValues>({
    defaultValues: { role: 'viewer', object_ref: '', effect: 'mask' },
  })

  const onSubmit = handleSubmit(async (values) => {
    const parsed = policySchema.safeParse(values)
    if (!parsed.success) {
      for (const issue of parsed.error.issues) {
        const key = issue.path[0]
        if (key === 'role' || key === 'object_ref' || key === 'effect') {
          setFieldError(key, { message: issue.message })
        }
      }
      return
    }
    setFormError(null)
    try {
      await add.mutateAsync(parsed.data)
    } catch (cause) {
      setFormError(parseApiError(cause))
    }
  })

  const decisions = policies.data?.items ?? []
  const objects = [...new Set(decisions.map((d) => d.object_ref))].sort()
  const firstTool = tools.data?.items[0]

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Policies"
        subtitle="Default deny. Most specific object reference wins."
      />
      {policies.isPending || tools.isPending ? <LoadingSkeleton rows={5} /> : null}
      {policies.error ? <ErrorState message={parseApiError(policies.error)} onRetry={() => void policies.refetch()} /> : null}
      {!policies.isPending && decisions.length === 0 ? (
        <EmptyState message="No policy decisions yet. Everything is denied by default." />
      ) : null}
      {objects.length > 0 ? (
        <div className="u-panel overflow-x-auto">
          <table className="u-table">
            <thead>
              <tr>
                <th>Object</th>
                {ROLES.map((role) => (
                  <th key={role}>{role}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {objects.map((objectRef) => (
                <tr key={objectRef}>
                  <td className="u-data">{objectRef}</td>
                  {ROLES.map((role) => {
                    const matching = decisions.filter((d) => d.role === role)
                    const exact = matching.find((d) => d.object_ref === objectRef)
                    const wildcardTable = matching.find(
                      (d) => d.object_ref === `${objectRef.split('.')[0]}.*`,
                    )
                    const global = matching.find((d) => d.object_ref === '*')
                    const effect = exact?.effect ?? wildcardTable?.effect ?? global?.effect
                    const style = effect ? EFFECT_STYLE[effect as keyof typeof EFFECT_STYLE] : EFFECT_STYLE.deny
                    return (
                      <td key={role} style={{ color: style.color }}>
                        <span aria-hidden="true">{style.shape}</span> {style.label}
                      </td>
                    )
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      <section className="u-panel p-4" aria-label="Permission tester">
        <h2 style={{ fontSize: 'var(--text-md)', fontWeight: 400 }}>Permission tester</h2>
        <p className="u-caption">
          {`View as ${session?.email ?? 'signed-out user'} (${session?.role ?? 'none'}). Runs the compiled tool with your active token.`}
        </p>
        {firstTool ? (
          <>
            <button
              type="button"
              className="u-btn mt-3"
              disabled={execute.isPending}
              onClick={() => execute.mutate({ toolId: firstTool.id, params: { limit: 2 } })}
            >
              Run {firstTool.name}
            </button>
            {execute.error ? <ErrorState message={parseApiError(execute.error)} /> : null}
            {execute.data ? (
              <p className="u-caption mt-3" aria-live="polite">
                {`${execute.data.row_count} rows. Applied policy: ${execute.data.policy_refs[0] ?? 'default-deny'}. Masked columns: ${execute.data.masked_columns.join(', ') || 'none'}.`}
              </p>
            ) : null}
          </>
        ) : (
          <p className="u-caption mt-3">No tools available to test.</p>
        )}
      </section>

      {session?.role === 'admin' ? (
        <form className="u-panel flex flex-col gap-3 p-4" onSubmit={onSubmit} noValidate>
          <h2 style={{ fontSize: 'var(--text-md)', fontWeight: 400 }}>Add policy decision</h2>
          <div className="grid gap-3 md:grid-cols-3">
            <div>
              <label className="u-label" htmlFor="policy-role">Role</label>
              <select id="policy-role" className="u-input mt-1" {...register('role')}>
                {ROLES.map((role) => <option key={role} value={role}>{role}</option>)}
              </select>
            </div>
            <div>
              <label className="u-label" htmlFor="policy-object">Object reference</label>
              <input id="policy-object" className="u-input mt-1" placeholder="cust.cst_email" {...register('object_ref')} />
              {errors.object_ref ? <p role="alert" style={{ color: 'var(--signal-red)' }}>{errors.object_ref.message}</p> : null}
            </div>
            <div>
              <label className="u-label" htmlFor="policy-effect">Effect</label>
              <select id="policy-effect" className="u-input mt-1" {...register('effect')}>
                <option value="allow">allow</option>
                <option value="mask">mask</option>
                <option value="deny">deny</option>
              </select>
            </div>
          </div>
          {formError ? <p role="alert" style={{ color: 'var(--signal-red)' }}>{formError}</p> : null}
          <button type="submit" className="u-btn u-btn-primary self-start" disabled={add.isPending}>
            Save decision
          </button>
        </form>
      ) : null}
    </div>
  )
}

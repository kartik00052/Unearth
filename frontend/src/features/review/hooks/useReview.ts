import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  approveContractApiV1ContractsContractIdApprovePost,
  compileContractApiV1ContractsContractIdCompilePost,
  editContractFieldApiV1ContractsContractIdFieldsFieldIdPatch,
  getProfileApiV1ProfilesSourceIdGet,
  listContractsApiV1ContractsGet,
  proposeContractApiV1SourcesSourceIdProposePost,
  type ColumnProfile,
  type ContractResponse,
} from '../../../api/generated'

export function useReview(sourceId: string | null) {
  const queryClient = useQueryClient()
  const contracts = useQuery({
    queryKey: ['contracts'],
    queryFn: async () => {
      const result = await listContractsApiV1ContractsGet()
      if (result.error) throw result.error
      return result.data
    },
  })
  const profile = useQuery({
    queryKey: ['profile', sourceId],
    enabled: Boolean(sourceId),
    queryFn: async () => {
      if (!sourceId) throw new Error('Source id required')
      const result = await getProfileApiV1ProfilesSourceIdGet({ path: { source_id: sourceId } })
      if (result.error) throw result.error
      return result.data
    },
  })
  const propose = useMutation({
    mutationFn: async (id: string) => {
      const result = await proposeContractApiV1SourcesSourceIdProposePost({
        path: { source_id: id },
        throwOnError: true,
      })
      return result.data
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['contracts'] })
    },
  })
  const editField = useMutation({
    mutationFn: async (args: { contractId: string; fieldId: string; meaning: string }) => {
      const result = await editContractFieldApiV1ContractsContractIdFieldsFieldIdPatch({
        path: { contract_id: args.contractId, field_id: args.fieldId },
        body: { meaning: args.meaning },
        throwOnError: true,
      })
      return result.data
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['contracts'] })
    },
  })
  const approve = useMutation({
    mutationFn: async (id: string) => {
      const result = await approveContractApiV1ContractsContractIdApprovePost({
        path: { contract_id: id },
        throwOnError: true,
      })
      return result.data
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['contracts'] })
    },
  })
  const compile = useMutation({
    mutationFn: async (id: string) => {
      const result = await compileContractApiV1ContractsContractIdCompilePost({
        path: { contract_id: id },
        throwOnError: true,
      })
      return result.data
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['tools'] })
      void queryClient.invalidateQueries({ queryKey: ['contracts'] })
    },
  })
  return { contracts, profile, propose, editField, approve, compile }
}

export function evidenceForField(
  field: ContractResponse['fields'][number],
  columns: ColumnProfile[],
): string[] {
  const matched = columns.find(
    (c) => c.table_name === field.table_name && c.column_name === field.column_name,
  )
  const items: string[] = []
  if (matched) {
    items.push(`${matched.data_type}, ${matched.distinct_count} distinct, ${(matched.null_rate * 100).toFixed(1)}% null`)
    if (matched.top_values && matched.top_values.length > 0) {
      items.push(`samples: ${matched.top_values.join(', ')}`)
    }
    if (matched.pii_types && matched.pii_types.length > 0) {
      items.push(`PII flagged: ${matched.pii_types.join(', ')}`)
    }
  }
  const provenance = field.provenance_jsonb
  if (provenance) {
    for (const [key, value] of Object.entries(provenance)) {
      if (typeof value === 'string') {
        items.push(`${key}: ${value}`)
      }
    }
  }
  return items
}

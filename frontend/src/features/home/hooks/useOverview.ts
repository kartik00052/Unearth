import { useQuery } from '@tanstack/react-query'
import {
  listAuditApiV1AuditGet,
  listContractsApiV1ContractsGet,
  getPoliciesApiV1PoliciesGet,
  listSourcesApiV1SourcesGet,
  listToolsApiV1ToolsGet,
} from '../../../api/generated'

export function useOverview() {
  const sources = useQuery({
    queryKey: ['sources'],
    queryFn: async () => {
      const result = await listSourcesApiV1SourcesGet()
      if (result.error) throw result.error
      return result.data
    },
  })
  const contracts = useQuery({
    queryKey: ['contracts'],
    queryFn: async () => {
      const result = await listContractsApiV1ContractsGet()
      if (result.error) throw result.error
      return result.data
    },
  })
  const tools = useQuery({
    queryKey: ['tools'],
    queryFn: async () => {
      const result = await listToolsApiV1ToolsGet()
      if (result.error) throw result.error
      return result.data
    },
  })
  const policies = useQuery({
    queryKey: ['policies'],
    queryFn: async () => {
      const result = await getPoliciesApiV1PoliciesGet()
      if (result.error) throw result.error
      return result.data
    },
  })
  const audit = useQuery({
    queryKey: ['audit'],
    queryFn: async () => {
      const result = await listAuditApiV1AuditGet()
      if (result.error) throw result.error
      return result.data
    },
  })
  return { sources, contracts, tools, policies, audit }
}

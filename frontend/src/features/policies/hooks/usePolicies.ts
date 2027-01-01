import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  addPolicyApiV1PoliciesPost,
  getPoliciesApiV1PoliciesGet,
} from '../../../api/generated'

export function usePolicies() {
  const queryClient = useQueryClient()
  const policies = useQuery({
    queryKey: ['policies'],
    queryFn: async () => {
      const result = await getPoliciesApiV1PoliciesGet()
      if (result.error) throw result.error
      return result.data
    },
  })
  const add = useMutation({
    mutationFn: async (body: { role: 'viewer' | 'reviewer' | 'admin'; object_ref: string; effect: 'allow' | 'mask' | 'deny' }) => {
      const result = await addPolicyApiV1PoliciesPost({ body, throwOnError: true })
      return result.data
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['policies'] })
    },
  })
  return { policies, add }
}

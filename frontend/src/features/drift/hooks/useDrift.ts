import { useMutation, useQueryClient } from '@tanstack/react-query'
import { driftCheckApiV1SourcesSourceIdDriftCheckPost } from '../../../api/generated'

export function useDrift() {
  const queryClient = useQueryClient()
  const check = useMutation({
    mutationFn: async (sourceId: string) => {
      const result = await driftCheckApiV1SourcesSourceIdDriftCheckPost({
        path: { source_id: sourceId },
        throwOnError: true,
      })
      return result.data
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['tools'] })
      void queryClient.invalidateQueries({ queryKey: ['contracts'] })
    },
  })
  return { check }
}

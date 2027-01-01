import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  createSourceApiV1SourcesPost,
  listSourcesApiV1SourcesGet,
  profileSourceApiV1SourcesSourceIdProfilePost,
} from '../../../api/generated'

export function useSources() {
  const queryClient = useQueryClient()
  const sources = useQuery({
    queryKey: ['sources'],
    queryFn: async () => {
      const result = await listSourcesApiV1SourcesGet()
      if (result.error) throw result.error
      return result.data
    },
  })
  const create = useMutation({
    mutationFn: async (body: { name: string; kind: 'postgres' | 'csv'; connection_ref: string }) => {
      const result = await createSourceApiV1SourcesPost({ body, throwOnError: true })
      return result.data
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['sources'] })
    },
  })
  const profile = useMutation({
    mutationFn: async (sourceId: string) => {
      const result = await profileSourceApiV1SourcesSourceIdProfilePost({
        path: { source_id: sourceId },
        throwOnError: true,
      })
      return result.data
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['profile'] })
    },
  })
  return { sources, create, profile }
}

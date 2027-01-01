import { useQuery } from '@tanstack/react-query'
import { getProfileApiV1ProfilesSourceIdGet } from '../../../api/generated'
import { listSourcesApiV1SourcesGet } from '../../../api/generated'

export function useProfile(sourceId: string | null) {
  const sources = useQuery({
    queryKey: ['sources'],
    queryFn: async () => {
      const result = await listSourcesApiV1SourcesGet()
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
  return { sources, profile }
}

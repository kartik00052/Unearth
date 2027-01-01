import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  executeToolApiV1ToolsToolIdExecutePost,
  listToolsApiV1ToolsGet,
} from '../../../api/generated'

export function useTools() {
  const queryClient = useQueryClient()
  const tools = useQuery({
    queryKey: ['tools'],
    queryFn: async () => {
      const result = await listToolsApiV1ToolsGet()
      if (result.error) throw result.error
      return result.data
    },
  })
  const execute = useMutation({
    mutationFn: async (args: { toolId: string; params: Record<string, unknown> }) => {
      const result = await executeToolApiV1ToolsToolIdExecutePost({
        path: { tool_id: args.toolId },
        body: { params: args.params },
        throwOnError: true,
      })
      return result.data
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['audit'] })
    },
  })
  return { tools, execute }
}

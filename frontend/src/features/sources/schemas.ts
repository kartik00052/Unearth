import { z } from 'zod'

export const sourceSchema = z.object({
  name: z.string().min(1, 'Give this source a name'),
  kind: z.enum(['postgres', 'csv']),
  connection_ref: z.string().min(1, 'Enter a read-only connection reference'),
})

export type SourceValues = z.infer<typeof sourceSchema>

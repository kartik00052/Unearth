import { z } from 'zod'

export const policySchema = z.object({
  role: z.enum(['viewer', 'reviewer', 'admin']),
  object_ref: z.string().min(1, 'Enter a table or table.column reference'),
  effect: z.enum(['allow', 'mask', 'deny']),
})

export type PolicyValues = z.infer<typeof policySchema>

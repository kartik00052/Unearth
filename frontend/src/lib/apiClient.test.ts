import { describe, expect, it } from 'vitest'
import { ApiError, parseApiError } from './apiClient'

describe('parseApiError', () => {
  it('returns ApiError message', () => {
    expect(parseApiError(new ApiError('TOOL_UNSAFE', 'Tool is paused', 409))).toBe('Tool is paused')
  })

  it('returns envelope error message', () => {
    expect(
      parseApiError({
        response: { status: 400, body: { error: { code: 'BAD', message: 'Bad request' } } },
      }),
    ).toBe('Bad request')
  })

  it('returns detail string', () => {
    expect(parseApiError({ response: { status: 401, body: { detail: 'Invalid token' } } })).toBe('Invalid token')
  })

  it('returns fallback for unknown errors', () => {
    expect(parseApiError({})).toBe('The request failed. Check your connection and try again.')
  })
})

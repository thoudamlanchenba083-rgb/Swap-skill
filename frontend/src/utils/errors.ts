import { isAxiosError } from 'axios'

/** Turns a DRF error response into a message plus per-field messages. */
export function parseApiError(e: unknown): { message: string; fields: Record<string, string> } {
  if (!isAxiosError(e)) return { message: 'Something went wrong. Please try again.', fields: {} }
  if (!e.response) return { message: 'Cannot reach the server. Is the backend running?', fields: {} }

  const raw = e.response.data as unknown
  const fields: Record<string, string> = {}
  let message = ''

  // Backend wraps errors as { error: { code, message, details } } (see backend/config/exceptions.py).
  let data: unknown = raw
  if (raw && typeof raw === 'object' && 'error' in raw) {
    const env = (raw as { error: { message?: string; details?: unknown } }).error
    if (env?.message) message = env.message
    data = env?.details ?? {}
  }

  if (data && typeof data === 'object') {
    for (const [key, val] of Object.entries(data as Record<string, unknown>)) {
      const text = Array.isArray(val) ? String(val[0]) : typeof val === 'string' ? val : ''
      if (!text) continue
      if (key === 'detail' || key === 'non_field_errors') message = text
      else fields[key] = text
    }
  }
  if (!message) {
    if (e.response.status === 429) message = 'Too many attempts. Please wait a moment.'
    else if (Object.keys(fields).length === 0) message = `Request failed (${e.response.status}).`
  }
  return { message, fields }
}
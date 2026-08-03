import { useState, useCallback } from 'react'
import { createLead, initiateCall } from '../services/api'
import type { LeadApiResponse, ApiError } from '../types'

interface UseLeadSubmitReturn {
  loading: boolean
  response: LeadApiResponse | null
  error: string | null
  submit: (phone: string) => Promise<void>
  reset: () => void
}

export function useLeadSubmit(): UseLeadSubmitReturn {
  const [loading, setLoading] = useState(false)
  const [response, setResponse] = useState<LeadApiResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const submit = useCallback(async (phone: string) => {
    setLoading(true)
    setResponse(null)
    setError(null)
    try {
      const result = await createLead({ phone })
      setResponse(result)
      if (result.data?.id) {
        await initiateCall(result.data.id)
      }
    } catch (err) {
      const apiError = err as ApiError
      const msg = apiError.errors?.[0] || apiError.message || 'An unexpected error occurred'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }, [])

  const reset = useCallback(() => {
    setLoading(false)
    setResponse(null)
    setError(null)
  }, [])

  return { loading, response, error, submit, reset }
}
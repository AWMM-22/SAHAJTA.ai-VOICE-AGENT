import { useState, useCallback } from 'react'

interface UsePhoneInputReturn {
  value: string
  error: string | null
  setValue: (val: string) => void
  validate: () => boolean
  reset: () => void
}

const COUNTRY_CODE = '+91'

export function usePhoneInput(): UsePhoneInputReturn {
  const [value, setValueState] = useState('')
  const [error, setError] = useState<string | null>(null)

  const setValue = useCallback((val: string) => {
    const digits = val.replace(/\D/g, '')
    if (digits.length <= 10) {
      setValueState(digits)
      setError(null)
    }
  }, [])

  const validate = useCallback((): boolean => {
    if (value.length === 0) {
      setError('Phone number is required')
      return false
    }
    if (value.length < 10) {
      setError('Phone number must be 10 digits')
      return false
    }
    setError(null)
    return true
  }, [value])

  const reset = useCallback(() => {
    setValueState('')
    setError(null)
  }, [])

  const fullPhone = `${COUNTRY_CODE}${value}`

  return { value: fullPhone, error, setValue, validate, reset }
}
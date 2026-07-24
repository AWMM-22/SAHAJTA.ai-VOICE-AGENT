import { FormEvent, useEffect } from 'react'
import PhoneInput from '../components/PhoneInput'
import Button from '../components/Button'
import ConnectionStatus from '../components/ConnectionStatus'
import { usePhoneInput } from '../hooks/usePhoneInput'
import { useLeadSubmit } from '../hooks/useLeadSubmit'

export default function HomePage() {
  const { value, error: phoneError, setValue, validate, reset: resetPhone } = usePhoneInput()
  const { loading, response, error: apiError, submit } = useLeadSubmit()

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    if (!validate()) return
    await submit(value)
  }

  useEffect(() => {
    if (response?.success) {
      resetPhone()
    }
  }, [response, resetPhone])

  return (
    <div className="w-full max-w-md mx-auto">
      <div className="text-center mb-10">
        <h1 className="text-4xl md:text-5xl font-bold text-white mb-3 tracking-tight">
          <span className="bg-gradient-to-r from-amber-400 to-orange-400 bg-clip-text text-transparent">
            Sunrise AI
          </span>
        </h1>
        <p className="text-gray-400 text-lg md:text-xl">
          AI-powered voice calling, reimagined.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <PhoneInput
          value={value}
          error={phoneError}
          disabled={loading}
          onChange={setValue}
        />
        <Button type="submit" loading={loading} disabled={loading}>
          {loading ? 'Submitting...' : 'Request Callback'}
        </Button>
      </form>

      <div className="mt-6">
        <ConnectionStatus
          loading={loading}
          response={response}
          error={apiError}
        />
      </div>
    </div>
  )
}
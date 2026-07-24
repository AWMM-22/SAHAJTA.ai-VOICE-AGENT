interface PhoneInputProps {
  value: string
  error: string | null
  disabled: boolean
  onChange: (value: string) => void
}

export default function PhoneInput({ value, error, disabled, onChange }: PhoneInputProps) {
  const displayValue = value.replace('+91', '')

  return (
    <div className="w-full">
      <label htmlFor="phone" className="block text-sm font-medium text-gray-300 mb-1.5">
        Phone Number
      </label>
      <div className="relative">
        <span className="absolute inset-y-0 left-0 flex items-center pl-4 text-gray-400 font-medium select-none pointer-events-none">
          +91
        </span>
        <input
          id="phone"
          type="tel"
          inputMode="numeric"
          autoComplete="tel"
          disabled={disabled}
          value={displayValue}
          onChange={(e) => onChange(e.target.value)}
          placeholder="9876543210"
          className={`
            w-full pl-12 pr-4 py-3 rounded-lg border text-white placeholder-gray-500
            bg-gray-800/50 backdrop-blur-sm transition-colors duration-200
            outline-none
            ${error
              ? 'border-red-500 focus:border-red-400'
              : 'border-gray-600 focus:border-amber-400'
            }
            ${disabled ? 'opacity-50 cursor-not-allowed' : 'hover:border-gray-500'}
          `}
        />
      </div>
      {error && (
        <p className="mt-1.5 text-sm text-red-400">{error}</p>
      )}
    </div>
  )
}
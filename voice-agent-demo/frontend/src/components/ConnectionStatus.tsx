interface ConnectionStatusProps {
  loading: boolean
  response: { success: boolean; message: string; phone_number?: string } | null
  error: string | null
}

export default function ConnectionStatus({ loading, response, error }: ConnectionStatusProps) {
  if (loading) {
    return (
      <div className="w-full p-4 rounded-lg bg-gray-800/30 border border-gray-700/50">
        <div className="flex items-center gap-3">
          <div className="animate-pulse w-3 h-3 rounded-full bg-amber-400" />
          <p className="text-gray-400 text-sm">Submitting your request...</p>
        </div>
      </div>
    )
  }

  if (response && response.success) {
    return (
      <div className="w-full p-4 rounded-lg bg-green-900/20 border border-green-700/50">
        <div className="flex items-center gap-3">
          <div className="w-3 h-3 rounded-full bg-green-400 shrink-0" />
          <div>
            <p className="text-green-300 text-sm font-medium">{response.message}</p>
          </div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="w-full p-4 rounded-lg bg-red-900/20 border border-red-700/50">
        <div className="flex items-center gap-3">
          <div className="w-3 h-3 rounded-full bg-red-400 shrink-0" />
          <p className="text-red-300 text-sm">{error}</p>
        </div>
      </div>
    )
  }

  return null
}
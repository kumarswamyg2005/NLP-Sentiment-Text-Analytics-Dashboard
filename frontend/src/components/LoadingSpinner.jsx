export default function LoadingSpinner({ message = 'Loading...' }) {
  return (
    <div className="flex flex-col items-center justify-center py-24 gap-3">
      <div className="w-8 h-8 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin" />
      <p className="text-slate-500 text-sm">{message}</p>
    </div>
  )
}

export function ErrorPanel({ message }) {
  return (
    <div className="bg-red-50 border border-red-200 rounded-xl p-5 text-sm">
      <p className="font-semibold text-red-700 mb-1">Error</p>
      <p className="text-red-600">{message}</p>
      {message?.includes('preprocess') && (
        <pre className="mt-3 bg-red-100 rounded px-3 py-2 text-xs text-red-800 font-mono">
          python preprocess.py
        </pre>
      )}
    </div>
  )
}

import React from 'react'
import { useMergerStore } from '../store/useMergerStore'

export function ProgressBar() {
  const phase = useMergerStore((s) => s.phase)
  const progress = useMergerStore((s) => s.progress)
  const status = useMergerStore((s) => s.status)
  const cancelJob = useMergerStore((s) => s.cancelJob)

  return (
    <div className="bg-white rounded-xl shadow p-6 space-y-4">
      <div className="flex justify-between items-center">
        <p className="font-semibold text-gray-700">{phase || 'Processing…'}</p>
        <span className="text-sm font-mono text-blue-600">{progress}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
        <div
          className="h-3 bg-blue-500 rounded-full transition-all duration-300"
          style={{ width: `${progress}%` }}
        />
      </div>
      {(status === 'uploading' || status === 'processing') && (
        <button
          onClick={() => cancelJob()}
          className="text-sm text-red-500 hover:text-red-700"
        >
          Cancel
        </button>
      )}
    </div>
  )
}

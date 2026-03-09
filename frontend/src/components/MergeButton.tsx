import React from 'react'
import { Merge } from 'lucide-react'
import { useMergerStore } from '../store/useMergerStore'

export function MergeButton() {
  const clips = useMergerStore((s) => s.clips)
  const status = useMergerStore((s) => s.status)
  const startMerge = useMergerStore((s) => s.startMerge)

  const disabled = clips.length < 2 || status === 'uploading' || status === 'processing'
  const loading = status === 'uploading' || status === 'processing'

  return (
    <button
      onClick={() => startMerge()}
      disabled={disabled}
      className={`flex items-center gap-2 px-6 py-3 rounded-xl font-semibold transition-colors text-white
        ${disabled ? 'bg-gray-300 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700 active:bg-blue-800'}`}
    >
      {loading ? (
        <svg className="animate-spin w-5 h-5" viewBox="0 0 24 24" fill="none">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v4l3-3-3-3v4a8 8 0 00-8 8h4z" />
        </svg>
      ) : (
        <Merge className="w-5 h-5" />
      )}
      {loading ? 'Processing…' : 'Merge Videos'}
    </button>
  )
}

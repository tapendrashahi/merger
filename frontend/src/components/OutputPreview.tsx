import React from 'react'
import { Download, RotateCcw } from 'lucide-react'
import { useMergerStore } from '../store/useMergerStore'

export function OutputPreview() {
  const downloadUrl = useMergerStore((s) => s.downloadUrl)
  const reset = useMergerStore((s) => s.reset)

  if (!downloadUrl) return null

  return (
    <div className="bg-white rounded-xl shadow p-6 space-y-4">
      <h3 className="font-semibold text-gray-700 text-lg">✅ Merge Complete!</h3>
      <video
        src={downloadUrl}
        controls
        className="w-full rounded-lg bg-black max-h-72"
      />
      <div className="flex gap-3 flex-wrap">
        <a
          href={downloadUrl}
          download
          className="flex items-center gap-2 px-5 py-2 bg-green-600 hover:bg-green-700 text-white rounded-xl font-semibold transition-colors"
        >
          <Download className="w-4 h-4" />
          Download
        </a>
        <button
          onClick={reset}
          className="flex items-center gap-2 px-5 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-xl font-semibold transition-colors"
        >
          <RotateCcw className="w-4 h-4" />
          Start Over
        </button>
      </div>
    </div>
  )
}

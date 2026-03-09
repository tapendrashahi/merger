import React from 'react'
import { DropZone } from './components/DropZone'
import { ClipCard } from './components/ClipCard'
import { TransitionSelector } from './components/TransitionSelector'
import { MergeButton } from './components/MergeButton'
import { ProgressBar } from './components/ProgressBar'
import { OutputPreview } from './components/OutputPreview'
import { useMergerStore } from './store/useMergerStore'
import { useJobProgress } from './hooks/useJobProgress'

export default function App() {
  const clips = useMergerStore((s) => s.clips)
  const status = useMergerStore((s) => s.status)
  const error = useMergerStore((s) => s.error)

  // Connect WebSocket when job is processing
  useJobProgress()

  const showProcessing = status === 'uploading' || status === 'processing'
  const showDone = status === 'done'

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm">
        <div className="max-w-3xl mx-auto px-4 py-4 flex items-center gap-3">
          <span className="text-2xl">🎬</span>
          <h1 className="text-xl font-bold text-gray-800">Video Merger</h1>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-4 py-8 space-y-6">
        {/* Error toast */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 rounded-xl p-4 text-sm">
            ⚠️ {error}
          </div>
        )}

        {/* Done screen */}
        {showDone && <OutputPreview />}

        {/* Processing screen */}
        {showProcessing && <ProgressBar />}

        {/* Upload + configure (always visible unless done) */}
        {!showDone && (
          <>
            <DropZone />

            {clips.length > 0 && (
              <>
                <div className="space-y-3">
                  <h2 className="font-semibold text-gray-700">
                    Clips ({clips.length})
                  </h2>
                  {clips.map((clip, i) => (
                    <ClipCard key={clip.id} clip={clip} index={i} />
                  ))}
                </div>

                <TransitionSelector />

                <div className="flex justify-end">
                  <MergeButton />
                </div>
              </>
            )}
          </>
        )}
      </main>
    </div>
  )
}

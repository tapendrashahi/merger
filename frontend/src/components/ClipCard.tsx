import React, { useRef } from 'react'
import { Trash2, GripVertical } from 'lucide-react'
import { TrimSlider } from './TrimSlider'
import { useMergerStore } from '../store/useMergerStore'
import type { Clip } from '../types'

interface Props {
  clip: Clip
  index: number
}

function fmtSize(bytes: number): string {
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function fmtDur(s: number): string {
  const m = Math.floor(s / 60)
  const sec = Math.floor(s % 60).toString().padStart(2, '0')
  return `${m}:${sec}`
}

export function ClipCard({ clip, index }: Props) {
  const removeClip = useMergerStore((s) => s.removeClip)
  const setTrim = useMergerStore((s) => s.setTrim)
  const videoRef = useRef<HTMLVideoElement>(null)

  const trimStart = clip.trim?.start ?? 0
  const trimEnd = clip.trim?.end ?? clip.duration

  const handleTrimChange = (start: number, end: number) => {
    setTrim(clip.id, start, end)
    if (videoRef.current) {
      videoRef.current.currentTime = start
    }
  }

  return (
    <div className="flex gap-3 bg-white rounded-xl shadow p-3 items-start">
      {/* Drag handle */}
      <div className="mt-2 text-gray-300 cursor-grab active:cursor-grabbing">
        <GripVertical className="w-5 h-5" />
      </div>

      {/* Index */}
      <div className="text-gray-400 font-bold text-sm mt-2 w-5 text-center">{index + 1}</div>

      {/* Thumbnail */}
      {clip.thumbnailUrl ? (
        <img
          src={clip.thumbnailUrl}
          className="w-24 h-16 object-cover rounded-lg flex-shrink-0"
          alt={clip.name}
        />
      ) : (
        <div className="w-24 h-16 bg-gray-200 rounded-lg flex-shrink-0 flex items-center justify-center text-gray-400 text-xs">
          No preview
        </div>
      )}

      {/* Info + controls */}
      <div className="flex-1 min-w-0 space-y-2">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <p className="font-medium text-sm truncate">{clip.name}</p>
            <p className="text-xs text-gray-400">
              {fmtSize(clip.size)} · {fmtDur(clip.duration)}
            </p>
          </div>
          <button
            onClick={() => removeClip(clip.id)}
            className="text-red-400 hover:text-red-600 flex-shrink-0 p-1"
            title="Remove clip"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>

        {clip.duration > 0 && (
          <TrimSlider
            duration={clip.duration}
            start={trimStart}
            end={trimEnd}
            onChange={handleTrimChange}
          />
        )}

        {/* Mini video preview */}
        <video
          ref={videoRef}
          src={URL.createObjectURL(clip.file)}
          className="w-full max-h-20 rounded object-contain bg-black"
          controls
          preload="none"
        />
      </div>
    </div>
  )
}

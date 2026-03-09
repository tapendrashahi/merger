import React, { useRef } from 'react'

interface Props {
  duration: number
  start: number
  end: number
  onChange: (start: number, end: number) => void
}

function fmt(s: number): string {
  const m = Math.floor(s / 60)
  const sec = (s % 60).toFixed(1).padStart(4, '0')
  return `${m}:${sec}`
}

export function TrimSlider({ duration, start, end, onChange }: Props) {
  const trackRef = useRef<HTMLDivElement>(null)

  const pct = (v: number) => (v / duration) * 100

  const handleDrag = (which: 'start' | 'end') => (e: React.MouseEvent) => {
    e.preventDefault()
    const track = trackRef.current
    if (!track) return
    const rect = track.getBoundingClientRect()

    const onMove = (ev: MouseEvent) => {
      const ratio = Math.max(0, Math.min(1, (ev.clientX - rect.left) / rect.width))
      const val = ratio * duration
      if (which === 'start') {
        onChange(Math.min(val, end - 0.1), end)
      } else {
        onChange(start, Math.max(val, start + 0.1))
      }
    }
    const onUp = () => {
      window.removeEventListener('mousemove', onMove)
      window.removeEventListener('mouseup', onUp)
    }
    window.addEventListener('mousemove', onMove)
    window.addEventListener('mouseup', onUp)
  }

  return (
    <div className="space-y-1 w-full">
      <div className="flex justify-between text-xs text-gray-500">
        <span>{fmt(start)}</span>
        <span>{fmt(end)}</span>
      </div>
      <div ref={trackRef} className="relative h-5 flex items-center">
        {/* Track background */}
        <div className="absolute inset-0 rounded h-2 top-1/2 -translate-y-1/2 bg-gray-200" />
        {/* Active range */}
        <div
          className="absolute h-2 top-1/2 -translate-y-1/2 bg-blue-500 rounded"
          style={{ left: `${pct(start)}%`, width: `${pct(end) - pct(start)}%` }}
        />
        {/* Start handle */}
        <div
          className="absolute w-4 h-4 rounded-full bg-white border-2 border-blue-500 cursor-ew-resize shadow"
          style={{ left: `calc(${pct(start)}% - 8px)` }}
          onMouseDown={handleDrag('start')}
        />
        {/* End handle */}
        <div
          className="absolute w-4 h-4 rounded-full bg-white border-2 border-blue-500 cursor-ew-resize shadow"
          style={{ left: `calc(${pct(end)}% - 8px)` }}
          onMouseDown={handleDrag('end')}
        />
      </div>
    </div>
  )
}

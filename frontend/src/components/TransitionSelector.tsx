import React from 'react'
import { useMergerStore } from '../store/useMergerStore'
import type { TransitionType } from '../types'

const OPTIONS: { value: TransitionType; label: string }[] = [
  { value: 'none', label: 'None' },
  { value: 'crossfade', label: 'Crossfade (Dissolve)' },
  { value: 'fade_to_black', label: 'Fade to Black' },
]

export function TransitionSelector() {
  const transition = useMergerStore((s) => s.transition)
  const transitionDuration = useMergerStore((s) => s.transitionDuration)
  const outputFilename = useMergerStore((s) => s.outputFilename)
  const setTransition = useMergerStore((s) => s.setTransition)
  const setTransitionDuration = useMergerStore((s) => s.setTransitionDuration)
  const setOutputFilename = useMergerStore((s) => s.setOutputFilename)

  return (
    <div className="bg-white rounded-xl shadow p-4 space-y-4">
      <h3 className="font-semibold text-gray-700">Transition</h3>
      <div className="flex flex-wrap gap-3">
        {OPTIONS.map((opt) => (
          <label key={opt.value} className="flex items-center gap-2 cursor-pointer">
            <input
              type="radio"
              name="transition"
              value={opt.value}
              checked={transition === opt.value}
              onChange={() => setTransition(opt.value)}
              className="accent-blue-600"
            />
            <span className="text-sm">{opt.label}</span>
          </label>
        ))}
      </div>

      {transition !== 'none' && (
        <div className="flex items-center gap-3">
          <label className="text-sm text-gray-600">Duration (s):</label>
          <input
            type="number"
            min={0.1}
            max={5}
            step={0.1}
            value={transitionDuration}
            onChange={(e) => setTransitionDuration(Number(e.target.value))}
            className="w-20 border rounded px-2 py-1 text-sm"
          />
        </div>
      )}

      <div className="flex items-center gap-3">
        <label className="text-sm text-gray-600">Output filename:</label>
        <div className="flex items-center">
          <input
            type="text"
            value={outputFilename}
            onChange={(e) => setOutputFilename(e.target.value)}
            className="border rounded-l px-2 py-1 text-sm w-40"
          />
          <span className="border border-l-0 rounded-r px-2 py-1 text-sm bg-gray-50 text-gray-500">
            .mp4
          </span>
        </div>
      </div>
    </div>
  )
}

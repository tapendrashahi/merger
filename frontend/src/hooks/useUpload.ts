import { useCallback } from 'react'
import { useMergerStore } from '../store/useMergerStore'
import type { Clip } from '../types'

function generateId(): string {
  return Math.random().toString(36).slice(2)
}

async function getVideoDuration(file: File): Promise<number> {
  return new Promise((resolve) => {
    const video = document.createElement('video')
    video.preload = 'metadata'
    video.onloadedmetadata = () => {
      resolve(video.duration)
      URL.revokeObjectURL(video.src)
    }
    video.onerror = () => resolve(0)
    video.src = URL.createObjectURL(file)
  })
}

async function captureFirstFrame(file: File): Promise<string> {
  return new Promise((resolve) => {
    const video = document.createElement('video')
    video.preload = 'metadata'
    const canvas = document.createElement('canvas')
    video.onloadeddata = () => {
      video.currentTime = 0
    }
    video.onseeked = () => {
      canvas.width = video.videoWidth || 160
      canvas.height = video.videoHeight || 90
      const ctx = canvas.getContext('2d')
      if (ctx) ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
      resolve(canvas.toDataURL('image/jpeg'))
      URL.revokeObjectURL(video.src)
    }
    video.onerror = () => resolve('')
    video.src = URL.createObjectURL(file)
  })
}

export function useUpload() {
  const addClip = useMergerStore((s) => s.addClip)

  const handleFiles = useCallback(
    async (files: File[]) => {
      for (const file of files) {
        const [duration, thumbnailUrl] = await Promise.all([
          getVideoDuration(file),
          captureFirstFrame(file),
        ])
        const clip: Clip = {
          id: generateId(),
          file,
          name: file.name,
          size: file.size,
          duration,
          thumbnailUrl,
          trim: null,
        }
        addClip(clip)
      }
    },
    [addClip],
  )

  return { handleFiles }
}

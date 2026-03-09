import { create } from 'zustand'
import type { Clip, TransitionType } from '../types'
import { uploadFiles, startMerge, cancelJob } from '../api/client'

interface MergerStore {
  // Clips
  clips: Clip[]
  addClip: (clip: Clip) => void
  removeClip: (id: string) => void
  reorderClips: (from: number, to: number) => void
  setTrim: (id: string, start: number, end: number) => void
  updateClipFileId: (id: string, fileId: string) => void

  // Settings
  transition: TransitionType
  transitionDuration: number
  outputFilename: string
  setTransition: (t: TransitionType) => void
  setTransitionDuration: (d: number) => void
  setOutputFilename: (name: string) => void

  // Job
  jobId: string | null
  phase: string
  progress: number
  status: 'idle' | 'uploading' | 'processing' | 'done' | 'error'
  downloadUrl: string | null
  error: string | null
  startMerge: () => Promise<void>
  cancelJob: () => Promise<void>
  reset: () => void

  // Internal
  setJobProgress: (phase: string, progress: number) => void
  setJobDone: (downloadUrl: string) => void
  setJobError: (error: string) => void
}

export const useMergerStore = create<MergerStore>((set, get) => ({
  clips: [],
  addClip: (clip) => set((s) => ({ clips: [...s.clips, clip] })),
  removeClip: (id) => set((s) => ({ clips: s.clips.filter((c) => c.id !== id) })),
  reorderClips: (from, to) =>
    set((s) => {
      const clips = [...s.clips]
      const [item] = clips.splice(from, 1)
      clips.splice(to, 0, item)
      return { clips }
    }),
  setTrim: (id, start, end) =>
    set((s) => ({
      clips: s.clips.map((c) => (c.id === id ? { ...c, trim: { start, end } } : c)),
    })),
  updateClipFileId: (id, fileId) =>
    set((s) => ({
      clips: s.clips.map((c) => (c.id === id ? { ...c, fileId } : c)),
    })),

  transition: 'none',
  transitionDuration: 0.5,
  outputFilename: 'merged_output',
  setTransition: (t) => set({ transition: t }),
  setTransitionDuration: (d) => set({ transitionDuration: d }),
  setOutputFilename: (name) => set({ outputFilename: name }),

  jobId: null,
  phase: '',
  progress: 0,
  status: 'idle',
  downloadUrl: null,
  error: null,

  startMerge: async () => {
    const { clips, transition, transitionDuration, outputFilename } = get()
    if (clips.length < 2) return

    set({ status: 'uploading', error: null, progress: 0, phase: 'Uploading' })

    try {
      // Upload all files at once
      const files = clips.map((c) => c.file)
      const fileIds = await uploadFiles(files)
      fileIds.forEach((fid, i) => {
        get().updateClipFileId(clips[i].id, fid)
      })

      set({ status: 'processing', phase: 'Queued', progress: 0 })

      const trimArgs = clips.map((c) => {
        if (!c.trim) return null
        return `${c.trim.start},${c.trim.end}`
      })

      const jobId = await startMerge({
        file_ids: fileIds,
        trim: trimArgs,
        transition,
        transition_duration: transitionDuration,
        output_filename: outputFilename.endsWith('.mp4') ? outputFilename : outputFilename + '.mp4',
      })

      set({ jobId })
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : String(err)
      set({ status: 'error', error: msg })
    }
  },

  cancelJob: async () => {
    const { jobId } = get()
    if (jobId) {
      try { await cancelJob(jobId) } catch { /* ignore */ }
    }
    set({ status: 'idle', jobId: null, phase: '', progress: 0 })
  },

  reset: () =>
    set({
      clips: [],
      jobId: null,
      phase: '',
      progress: 0,
      status: 'idle',
      downloadUrl: null,
      error: null,
      outputFilename: 'merged_output',
    }),

  setJobProgress: (phase, progress) => set({ phase, progress }),
  setJobDone: (downloadUrl) => set({ status: 'done', downloadUrl, progress: 100, phase: 'Done' }),
  setJobError: (error) => set({ status: 'error', error }),
}))

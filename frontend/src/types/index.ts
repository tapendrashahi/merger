export interface Clip {
  id: string
  file: File
  fileId?: string
  name: string
  size: number
  duration: number
  thumbnailUrl: string
  trim: { start: number; end: number } | null
}

export type TransitionType = 'none' | 'crossfade' | 'fade_to_black'

export interface JobStatus {
  job_id: string
  status: 'queued' | 'running' | 'done' | 'error' | 'cancelled'
  phase: string
  progress: number
  download_url?: string
  error?: string
}

export interface WsMessage {
  phase: string
  progress: number
  done: boolean
  download_url?: string
  error?: string
  heartbeat?: boolean
}

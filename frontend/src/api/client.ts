import axios from 'axios'
import type { JobStatus } from '../types'

const api = axios.create({
  baseURL: '',
  timeout: 0, // large file uploads
})

export async function uploadFiles(files: File[]): Promise<string[]> {
  const form = new FormData()
  files.forEach((f) => form.append('files', f))
  const { data } = await api.post<{ file_ids: string[] }>('/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data.file_ids
}

export async function startMerge(payload: {
  file_ids: string[]
  trim: (string | null)[]
  transition: string
  transition_duration: number
  output_filename: string
}): Promise<string> {
  const { data } = await api.post<{ job_id: string }>('/merge', payload)
  return data.job_id
}

export async function getJobStatus(jobId: string): Promise<JobStatus> {
  const { data } = await api.get<JobStatus>(`/jobs/${jobId}`)
  return data
}

export async function cancelJob(jobId: string): Promise<void> {
  await api.delete(`/jobs/${jobId}`)
}

export function getDownloadUrl(jobId: string): string {
  return `/jobs/${jobId}/download`
}

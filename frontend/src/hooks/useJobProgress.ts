import { useEffect, useRef } from 'react'
import { useMergerStore } from '../store/useMergerStore'
import type { WsMessage } from '../types'
import { getJobStatus } from '../api/client'

export function useJobProgress() {
  const jobId = useMergerStore((s) => s.jobId)
  const status = useMergerStore((s) => s.status)
  const setJobProgress = useMergerStore((s) => s.setJobProgress)
  const setJobDone = useMergerStore((s) => s.setJobDone)
  const setJobError = useMergerStore((s) => s.setJobError)
  const wsRef = useRef<WebSocket | null>(null)
  const retryRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  useEffect(() => {
    if (!jobId || status !== 'processing') return

    let active = true

    const connect = () => {
      if (!active) return
      const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
      const ws = new WebSocket(`${protocol}://${window.location.host}/ws/${jobId}`)
      wsRef.current = ws

      ws.onmessage = (evt) => {
        if (!active) return
        const msg: WsMessage = JSON.parse(evt.data)
        if (msg.heartbeat) return
        if (msg.done) {
          if (msg.error) {
            setJobError(msg.error)
          } else if (msg.download_url) {
            setJobDone(msg.download_url)
          }
        } else {
          setJobProgress(msg.phase, msg.progress)
        }
      }

      ws.onerror = () => { /* suppress — handled in onclose */ }

      ws.onclose = () => {
        if (!active) return
        getJobStatus(jobId)
          .then((job) => {
            if (!active) return
            if (job.status === 'done' && job.download_url) {
              setJobDone(job.download_url)
            } else if (job.status === 'error') {
              setJobError(job.error ?? 'Unknown error')
            } else if (job.status === 'running' || job.status === 'queued') {
              setJobProgress(job.phase, job.progress)
              retryRef.current = setTimeout(connect, 1000)
            }
          })
          .catch(() => {
            if (!active) return
            retryRef.current = setTimeout(connect, 2000)
          })
      }
    }

    connect()

    return () => {
      active = false
      if (retryRef.current) clearTimeout(retryRef.current)
      wsRef.current?.close()
    }
  }, [jobId, status, setJobProgress, setJobDone, setJobError])

  return wsRef
}

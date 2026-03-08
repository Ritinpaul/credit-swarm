/**
 * useAgentStream — WebSocket hook for real-time agent events.
 *
 * Usage:
 *   const { events, connected } = useAgentStream(analysisId)
 */
import { useState, useEffect, useRef, useCallback } from 'react'

const WS_BASE = import.meta.env.VITE_WS_URL || 'ws://localhost:8000'

export function useAgentStream(analysisId) {
  const [events, setEvents]       = useState([])
  const [connected, setConnected] = useState(false)
  const wsRef                     = useRef(null)
  const pingRef                   = useRef(null)

  const connect = useCallback(() => {
    if (!analysisId) return
    const ws = new WebSocket(`${WS_BASE}/ws/analysis/${analysisId}`)
    wsRef.current = ws

    ws.onopen = () => {
      setConnected(true)
      // Ping every 25s to keep the connection alive
      pingRef.current = setInterval(() => ws.send('ping'), 25_000)
    }

    ws.onmessage = (e) => {
      try {
        const event = JSON.parse(e.data)
        if (event.event_type === 'pong') return // ignore pings
        setEvents((prev) => [...prev, event])
      } catch {}
    }

    ws.onclose  = () => { setConnected(false); clearInterval(pingRef.current) }
    ws.onerror  = () => { setConnected(false) }
  }, [analysisId])

  useEffect(() => {
    connect()
    return () => {
      clearInterval(pingRef.current)
      wsRef.current?.close()
    }
  }, [connect])

  const clearEvents = useCallback(() => setEvents([]), [])

  return { events, connected, clearEvents }
}

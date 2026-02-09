import { ref, reactive } from 'vue'
import { defineStore } from 'pinia'
import api, { CreateStreamRequest, Detection } from '@/services/api'

export interface Alert {
  id: string
  type: 'HELMET_VIOLATION' | 'VEST_VIOLATION'
  timestamp: number
  message: string
}

export const useStreamStore = defineStore('stream', () => {
  // State
  const streamId = ref<string | null>(null)
  const isRunning = ref(false)
  const isConnected = ref(false)

  const streamConfig = reactive({
    sourceType: 'file' as 'file' | 'gcs',
    sourcePath: '',
    fps: 5,
    resolution: '640x640',
    mode: 'stream' as 'stream' | 'frame',
  })

  const currentFrame = ref<string | null>(null)
  const detections = ref<Detection[]>([])
  const ppeStatus = ref<'COMPLIANT' | 'HELMET_VIOLATION' | 'VEST_VIOLATION'>('COMPLIANT')
  const latencyMs = ref(0)
  const currentFps = ref(0)

  const alerts = ref<Alert[]>([])
  const frameCount = ref(0)
  const violationCount = ref(0)
  const isEndOfStream = ref(false)

  // WebSocket connection
  let ws: WebSocket | null = null
  let reconnectAttempts = 0
  const maxReconnectAttempts = 5

  // Actions
  async function createStream(request: CreateStreamRequest) {
    const response = await api.createStream(request)
    streamId.value = response.stream_id
    
    // Store config
    streamConfig.sourceType = request.source_type
    streamConfig.sourcePath = request.source_path
    streamConfig.fps = request.fps
    streamConfig.resolution = request.resolution
    streamConfig.mode = request.mode
    
    isRunning.value = true
  }

  function connectWebSocket() {
    if (!streamId.value) return
    if (ws) {
      ws.close()
    }

    ws = api.connectWebSocket(streamId.value, streamConfig.mode)

    ws.onopen = () => {
      console.log('WebSocket connected')
      isConnected.value = true
      reconnectAttempts = 0
    }

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data)

      if (message.status === 'EOS') {
        isEndOfStream.value = true
        console.log('End of stream')
        return
      }

      currentFrame.value = message.frame
      detections.value = message.detections
      ppeStatus.value = message.ppe_status
      latencyMs.value = message.latency_ms
      currentFps.value = message.fps
      frameCount.value = (frameCount.value || 0) + 1
      
      if (message.ppe_status !== 'COMPLIANT') {
        violationCount.value = (violationCount.value || 0) + 1
        // Add alert for new violations
        const alertId = `alert-${Date.now()}`
        if (!alerts.value.some(a => a.type === message.ppe_status)) {
          alerts.value.unshift({
            id: alertId,
            type: message.ppe_status,
            timestamp: message.timestamp,
            message: `Violation detected: ${message.ppe_status.replace('_', ' ')}`,
          })
        }
      }
    }

    ws.onclose = () => {
      console.log('WebSocket disconnected')
      isConnected.value = false
      if (isRunning.value && reconnectAttempts < maxReconnectAttempts) {
        reconnectAttempts++
        setTimeout(connectWebSocket, 2000)
      }
    }

    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
    }
  }

  async function stopStream() {
    if (streamId.value) {
      await api.stopStream(streamId.value)
    }
    if (ws) {
      ws.close()
    }
    isRunning.value = false
    streamId.value = null
  }

  function requestNextFrame() {
    if (ws && isConnected.value) {
      ws.send(JSON.stringify({ command: 'next_frame' }))
    }
  }

  function clearAlerts() {
    alerts.value = []
  }

  function drawDetectionsOnCanvas(canvas: HTMLCanvasElement) {
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    detections.value.forEach((det) => {
      const [x1, y1, x2, y2] = det.bbox
      const width = x2 - x1
      const height = y2 - y1

      // Draw box
      ctx.strokeStyle = '#00ff00'
      ctx.lineWidth = 2
      ctx.strokeRect(x1, y1, width, height)

      // Draw label
      ctx.fillStyle = '#00ff00'
      ctx.font = '14px Arial'
      ctx.fillText(`${det.class_name} ${det.confidence.toFixed(2)}`, x1, y1 - 5)
    })
  }

  return {
    // State
    streamId,
    isRunning,
    isConnected,
    streamConfig,
    currentFrame,
    detections,
    ppeStatus,
    latencyMs,
    currentFps,
    alerts,
    frameCount,
    violationCount,
    isEndOfStream,
    // Actions
    createStream,
    connectWebSocket,
    stopStream,
    requestNextFrame,
    clearAlerts,
    drawDetectionsOnCanvas,
  }
})

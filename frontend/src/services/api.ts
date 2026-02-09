import axios, { AxiosInstance } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface CreateStreamRequest {
  source_type: 'file' | 'gcs'
  source_path: string
  fps: number
  resolution: string
  mode: 'stream' | 'frame'
}

export interface CreateStreamResponse {
  stream_id: string
}

export interface Detection {
  class_name: string
  confidence: number
  bbox: [number, number, number, number]
}

export interface WebSocketMessage {
  frame: string // base64
  detections: Detection[]
  ppe_status: 'COMPLIANT' | 'HELMET_VIOLATION' | 'VEST_VIOLATION'
  latency_ms: number
  fps: number
  timestamp: number
}

export interface StreamState {
  stream_id: string
  status: string
  fps: number
  batch_size: number
  active_violations: number
  source_type: string
  source_path: string
  created_at: number
  frame_count: number
  violation_count: number
}

class APIService {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
    })
  }

  async createStream(request: CreateStreamRequest): Promise<CreateStreamResponse> {
    const response = await this.client.post('/streams/create', request)
    return response.data
  }

  async stopStream(streamId: string): Promise<void> {
    await this.client.post(`/streams/${streamId}/stop`)
  }

  async getStream(streamId: string): Promise<StreamState> {
    const response = await this.client.get(`/streams/${streamId}`)
    return response.data
  }

  async healthCheck(): Promise<{ status: string }> {
    const response = await this.client.get('/health')
    return response.data
  }

  connectWebSocket(streamId: string, mode: 'stream' | 'frame'): WebSocket {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.hostname}:8000/streams/ws/${streamId}?mode=${mode}`
    return new WebSocket(wsUrl)
  }
}

export default new APIService()

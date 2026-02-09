<template>
  <div class="stream-container">
    <div class="header">
      <h1>🎬 Live Stream</h1>
      <button @click="handleStop" class="btn btn-danger">Stop Stream</button>
    </div>

    <div class="content">
      <!-- Video Canvas -->
      <div class="video-section">
        <div class="canvas-wrapper">
          <canvas ref="videoCanvas" class="video-canvas"></canvas>
          <div v-if="!streamStore.isConnected" class="connecting">
            Connecting...
          </div>
        </div>
      </div>

      <!-- Right Panels -->
      <div class="panels">
        <!-- PPE Status Panel -->
        <div class="panel status-panel">
          <h2>PPE Status</h2>
          <div
            class="status-badge"
            :class="{
              compliant: streamStore.ppeStatus === 'COMPLIANT',
              violation: streamStore.ppeStatus !== 'COMPLIANT',
            }"
          >
            {{ streamStore.ppeStatus.replace('_', ' ') }}
          </div>
          <div class="status-details">
            <p><strong>Frames Processed:</strong> {{ streamStore.frameCount }}</p>
            <p><strong>Violations Detected:</strong> {{ streamStore.violationCount }}</p>
            <p><strong>FPS:</strong> {{ streamStore.currentFps.toFixed(1) }}</p>
            <p><strong>Latency:</strong> {{ streamStore.latencyMs }}ms</p>
          </div>
        </div>

        <!-- Metrics Panel -->
        <div class="panel metrics-panel">
          <h2>Detections</h2>
          <div v-if="streamStore.detections.length === 0" class="no-detections">
            No detections yet
          </div>
          <div v-else class="detections-list">
            <div
              v-for="(det, idx) in streamStore.detections"
              :key="idx"
              class="detection-item"
            >
              <span class="detection-class">{{ det.class_name }}</span>
              <span class="detection-confidence">
                {{ (det.confidence * 100).toFixed(1) }}%
              </span>
            </div>
          </div>
        </div>

        <!-- Alerts Panel -->
        <div class="panel alerts-panel">
          <div class="alerts-header">
            <h2>Alerts</h2>
            <button
              v-if="streamStore.alerts.length > 0"
              @click="streamStore.clearAlerts"
              class="btn btn-small"
            >
              Clear
            </button>
          </div>
          <div v-if="streamStore.alerts.length === 0" class="no-alerts">
            No alerts
          </div>
          <div v-else class="alerts-list">
            <div
              v-for="alert in streamStore.alerts"
              :key="alert.id"
              class="alert-item"
              :class="{
                helmet: alert.type === 'HELMET_VIOLATION',
                vest: alert.type === 'VEST_VIOLATION',
              }"
            >
              <span class="alert-type">{{ alert.type.replace('_', ' ') }}</span>
              <span class="alert-time">{{ formatTime(alert.timestamp) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Navigation Controls for Frame-by-Frame Analysis -->
    <div v-if="isFrameMode" class="navigation-controls">
      <button
        @click="requestNextFrame"
        class="btn btn-small"
        :disabled="isEndOfStream"
      >
        Next Frame
      </button>
      <button @click="handleStop" class="btn btn-danger btn-small">
        Stop
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useStreamStore } from '@/store/streamStore'

const router = useRouter()
const streamStore = useStreamStore()
const videoCanvas = ref<HTMLCanvasElement | null>(null)
const isFrameMode = ref(false)
const isEndOfStream = ref(false)

const animationFrameId = ref<number | null>(null)

function formatTime(timestamp: number): string {
  const date = new Date(timestamp)
  return date.toLocaleTimeString()
}

function drawFrame() {
  if (!videoCanvas.value || !streamStore.currentFrame) return

  const ctx = videoCanvas.value.getContext('2d')
  if (!ctx) return

  const img = new Image()
  img.src = `data:image/jpeg;base64,${streamStore.currentFrame}`
  img.onload = () => {
    if (videoCanvas.value) {
      videoCanvas.value.width = img.width
      videoCanvas.value.height = img.height
      ctx.drawImage(img, 0, 0)
      streamStore.drawDetectionsOnCanvas(videoCanvas.value)
    }
  }
}

async function handleStop() {
  try {
    await streamStore.stopStream()
    router.push('/')
  } catch (error) {
    console.error('Error stopping stream:', error)
  }
}

function requestNextFrame() {
  if (streamStore.isConnected && !isEndOfStream.value) {
    streamStore.requestNextFrame()
  }
}

onMounted(() => {
  if (!streamStore.streamId) {
    router.push('/')
    return
  }

  isFrameMode.value = streamStore.streamConfig.mode === 'frame'
  streamStore.connectWebSocket()

  if (!isFrameMode.value) {
    animationFrameId.value = requestAnimationFrame(drawLoop)
  }
})

onUnmounted(() => {
  if (animationFrameId.value) {
    cancelAnimationFrame(animationFrameId.value)
  }
})

watch(
  () => streamStore.currentFrame,
  () => {
    if (isFrameMode.value) {
      drawFrame()
    }
  }
)

watch(
  () => streamStore.isEndOfStream,
  (newVal) => {
    isEndOfStream.value = newVal
  }
)

function drawLoop() {
  drawFrame()
  animationFrameId.value = requestAnimationFrame(drawLoop)
}
</script>

<style scoped>
.stream-container {
  min-height: 100vh;
  background: #0f0f0f;
  color: #fff;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #1a1a1a;
}

h1 {
  margin: 0;
  font-size: 2rem;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-danger {
  background: #e74c3c;
  color: white;
}

.btn-danger:hover {
  background: #c0392b;
  transform: translateY(-2px);
}

.btn-small {
  padding: 6px 12px;
  background: #667eea;
  color: white;
  font-size: 0.85rem;
}

.btn-small:hover {
  background: #5568d3;
}

.content {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 20px;
}

.video-section {
  min-height: 500px;
}

.canvas-wrapper {
  position: relative;
  width: 100%;
  background: #1a1a1a;
  border-radius: 8px;
  overflow: hidden;
}

.video-canvas {
  width: 100%;
  height: auto;
  border-radius: 8px;
  background: #000;
}

.connecting {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(0, 0, 0, 0.7);
  padding: 20px;
  border-radius: 8px;
  color: #fff;
  font-size: 1.1rem;
}

.panels {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.panel {
  background: #1a1a1a;
  border-radius: 8px;
  padding: 15px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.panel h2 {
  margin: 0 0 15px 0;
  font-size: 1.1rem;
  color: #fff;
}

.status-panel {
  min-height: 200px;
}

.status-badge {
  padding: 15px;
  border-radius: 6px;
  font-size: 1.3rem;
  font-weight: 700;
  text-align: center;
  margin-bottom: 15px;
  transition: all 0.3s;
}

.status-badge.compliant {
  background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);
  color: white;
}

.status-badge.violation {
  background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
  color: white;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%,
  100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.02);
  }
}

.status-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 0.9rem;
  color: #aaa;
}

.status-details p {
  margin: 0;
}

.metrics-panel {
  max-height: 250px;
  overflow-y: auto;
}

.no-detections,
.no-alerts {
  color: #666;
  text-align: center;
  padding: 20px;
}

.detections-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detection-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px;
  background: #2a2a2a;
  border-radius: 4px;
  font-size: 0.9rem;
}

.detection-class {
  font-weight: 600;
  color: #667eea;
}

.detection-confidence {
  color: #aaa;
}

.alerts-panel {
  max-height: 300px;
  overflow-y: auto;
  flex: 1;
}

.alerts-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.alerts-header h2 {
  margin: 0;
}

.alerts-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.alert-item {
  padding: 8px;
  border-left: 4px solid;
  border-radius: 4px;
  background: #2a2a2a;
  font-size: 0.85rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.alert-item.helmet {
  border-left-color: #f39c12;
  color: #f39c12;
}

.alert-item.vest {
  border-left-color: #e74c3c;
  color: #e74c3c;
}

.alert-type {
  font-weight: 600;
}

.alert-time {
  font-size: 0.75rem;
  opacity: 0.7;
}

.navigation-controls {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

@media (max-width: 1200px) {
  .content {
    grid-template-columns: 1fr;
  }

  .panels {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  }
}
</style>

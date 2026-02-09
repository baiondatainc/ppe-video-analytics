<template>
  <div class="setup-container">
    <div class="setup-card">
      <h1>🎬 PPE Detection Platform</h1>
      <p class="subtitle">Real-time Personal Protective Equipment Detection</p>

      <form @submit.prevent="handleSubmit">
        <!-- Source Type -->
        <div class="form-group">
          <label for="sourceType">Video Source Type</label>
          <select v-model="form.sourceType" id="sourceType" required>
            <option value="file">Upload File</option>
            <option value="gcs">GCS Path</option>
          </select>
        </div>

        <!-- Source Path -->
        <div class="form-group">
          <label for="sourcePath">Source Path</label>
          <input
            id="sourcePath"
            v-model="form.sourcePath"
            type="text"
            placeholder="/path/to/your/video.mp4 or gs://bucket/video.mp4"
            required
          />
        </div>

        <div class="form-group">
          <label for="mode">Analysis Mode</label>
          <select id="mode" v-model="form.mode">
            <option value="stream">Live Stream</option>
            <option value="frame">Frame-by-Frame</option>
          </select>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="fps">FPS</label>
            <input
              v-model.number="form.fps"
              type="number"
              id="fps"
              min="1"
              max="30"
              required
            />
          </div>

          <!-- Resolution -->
          <div class="form-group">
            <label for="resolution">Resolution</label>
            <select v-model="form.resolution" id="resolution" required>
              <option value="320x320">320x320</option>
              <option value="480x480">480x480</option>
              <option value="640x640">640x640</option>
              <option value="720x720">720x720</option>
            </select>
          </div>
        </div>

        <!-- Error Message -->
        <div v-if="error" class="error-message">
          {{ error }}
        </div>

        <!-- Submit Button -->
        <button type="submit" :disabled="isLoading" class="btn btn-primary">
          {{ isLoading ? 'Starting Stream...' : 'Start Stream' }}
        </button>
      </form>

      <!-- Info -->
      <div class="info-section">
        <h3>ℹ️ How to Use</h3>
        <ul>
          <li>Select your video source type (file or GCS)</li>
          <li>Provide the path to the video file</li>
          <li>Configure FPS and resolution</li>
          <li>Click "Start Stream" to begin processing</li>
          <li>View real-time PPE detections on the next screen</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useStreamStore } from '@/store/streamStore'

const router = useRouter()
const streamStore = useStreamStore()

const form = ref({
  sourceType: 'file' as 'file' | 'gcs',
  sourcePath: '',
  fps: 5,
  resolution: '640x640',
  mode: 'stream' as 'stream' | 'frame',
})

const isLoading = ref(false)
const error = ref<string | null>(null)

async function handleSubmit() {
  error.value = null
  isLoading.value = true

  try {
    await streamStore.createStream({
      source_type: form.value.sourceType,
      source_path: form.value.sourcePath,
      fps: form.value.fps,
      resolution: form.value.resolution,
      mode: form.value.mode,
    })
    router.push(`/stream/${streamStore.streamId}`)
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'An unknown error occurred.'
    isLoading.value = false
  }
}
</script>

<style scoped>
.setup-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.setup-card {
  background: white;
  border-radius: 12px;
  padding: 40px;
  max-width: 500px;
  width: 100%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

h1 {
  color: #333;
  margin: 0 0 10px 0;
  font-size: 2.5rem;
}

.subtitle {
  color: #666;
  margin: 0 0 30px 0;
  font-size: 1.1rem;
}

form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-row {
  display: flex;
  gap: 20px;
}

label {
  font-weight: 600;
  color: #333;
  font-size: 0.95rem;
}

input,
select {
  padding: 10px 12px;
  border: 2px solid #e0e0e0;
  border-radius: 6px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

input:focus,
select:focus {
  outline: none;
  border-color: #667eea;
}

.error-message {
  padding: 12px;
  background-color: #fee;
  color: #c33;
  border-radius: 6px;
  font-size: 0.9rem;
}

.btn {
  padding: 12px;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.info-section {
  margin-top: 30px;
  padding: 20px;
  background: #f5f5f5;
  border-radius: 8px;
}

.info-section h3 {
  margin: 0 0 10px 0;
  color: #333;
}

.info-section ul {
  margin: 0;
  padding-left: 20px;
  color: #666;
  line-height: 1.6;
}
</style>

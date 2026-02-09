# 🎬 Real-Time PPE Detection Platform

A real-time Personal Protective Equipment (PPE) detection system built with Vue.js, FastAPI, and Google Vertex AI.

## 📋 Features

- **Real-time Video Processing**: Stream video files and extract frames at configurable FPS
- **AI-Powered Detection**: Uses Google Vertex AI for PPE object detection
- **Live Visualization**: WebSocket-based real-time frame streaming with bounding boxes
- **PPE Compliance Tracking**: Automatic detection of helmet and vest violations
- **Alert System**: Real-time alerts for PPE compliance violations
- **Performance Metrics**: Live FPS, latency, and violation tracking

## 🏗️ Architecture

```
Browser (Vue.js SPA)
        ↓ HTTPS/WebSocket
FastAPI Backend
        ↓ SDK Calls
Google Vertex AI
```

## 📦 Tech Stack

### Frontend
- Vue.js 3
- TypeScript
- Vite
- Pinia (State Management)
- Axios (HTTP Client)
- HTML5 Canvas

### Backend
- FastAPI
- Python 3.10+
- Google Cloud Aiplatform SDK
- OpenCV
- FFmpeg

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 16+
- Google Cloud Project with Vertex AI enabled
- FFmpeg installed

### Installation

1. **Clone the repository**
   ```bash
   cd /home/siva/work/codebase/ppe/video-analytics
   ```

2. **Setup with one command**
   ```bash
   make full-setup
   ```

   Or step by step:

   ```bash
   # Install uv
   make install-uv

   # Setup Python environment
   make setup-env

   # Install dependencies
   make backend-deps
   make frontend-deps

   # Setup Google Cloud
   make gcloud-auth
   make gcloud-app-credentials
   ```

3. **Configure Google Cloud**
   
   Create a `.env` file in the `backend` directory:
   ```bash
   cp backend/.env.example backend/.env
   ```

   Edit `backend/.env` with your GCP credentials:
   ```
   GCP_PROJECT_ID=your-project-id
   GCP_REGION=us-central1
   VERTEX_ENDPOINT_ID=your-endpoint-id
   ```

### Running the Application

**Terminal 1 - Backend:**
```bash
make dev-backend
```

The backend will start at `http://localhost:8000`

**Terminal 2 - Frontend:**
```bash
make dev-frontend
```

The frontend will start at `http://localhost:5173`

### Using the Application

1. Open `http://localhost:5173` in your browser
2. Configure your stream:
   - Select source type (File or GCS)
   - Enter video path
   - Set FPS (1-30, default: 5)
   - Select resolution (320x320 to 720x720)
3. Click "Start Stream"
4. Watch real-time PPE detection with alerts

## 📚 API Documentation

### REST Endpoints

**Health Check**
```
GET /health
Response: { status: "healthy", version: "0.1.0" }
```

**Create Stream**
```
POST /streams/create
Request: {
  "source_type": "file | gcs",
  "source_path": "string",
  "fps": 5,
  "resolution": "640x640"
}
Response: { "stream_id": "abc123" }
```

**Stop Stream**
```
POST /streams/{stream_id}/stop
Response: { "status": "stopped", "stream_id": "abc123" }
```

**Get Stream State**
```
GET /streams/{stream_id}
Response: { stream state object }
```

### WebSocket Protocol

**Connection**
```
WS /streams/ws/{stream_id}
```

**Message Format**
```json
{
  "frame": "<base64-jpeg>",
  "detections": [
    {
      "class_name": "helmet",
      "confidence": 0.92,
      "bbox": [x1, y1, x2, y2]
    }
  ],
  "ppe_status": "COMPLIANT | HELMET_VIOLATION | VEST_VIOLATION",
  "latency_ms": 120,
  "fps": 5,
  "timestamp": 1234567890.123
}
```

## 🔧 Configuration

### Backend Configuration

Set environment variables in `backend/.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `GCP_PROJECT_ID` | - | Google Cloud Project ID |
| `GCP_REGION` | `us-central1` | GCP Region |
| `VERTEX_ENDPOINT_ID` | - | Vertex AI Endpoint ID |
| `PORT` | `8000` | Server port |
| `BATCH_SIZE` | `8` | Inference batch size |
| `CONFIDENCE_THRESHOLD` | `0.5` | Detection confidence threshold |
| `LOG_LEVEL` | `INFO` | Logging level |

### Frontend Configuration

Edit `frontend/.env`:

```
VITE_API_URL=http://localhost:8000
```

## 📁 Project Structure

```
video-analytics/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── health.py
│   │   │   └── streams.py
│   │   ├── models/
│   │   │   └── schemas.py
│   │   ├── services/
│   │   │   ├── inference_service.py
│   │   │   ├── ppe_rules.py
│   │   │   ├── vertex_client.py
│   │   │   └── video_service.py
│   │   ├── state/
│   │   │   └── stream_state.py
│   │   ├── workers/
│   │   │   └── frame_worker.py
│   │   └── main.py
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
├── frontend/
│   ├── src/
│   │   ├── router/
│   │   │   └── index.ts
│   │   ├── store/
│   │   │   └── streamStore.ts
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── views/
│   │   │   ├── SetupView.vue
│   │   │   └── StreamView.vue
│   │   ├── App.vue
│   │   └── main.ts
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── .env
└── Makefile
```

## 🧪 Testing

Run backend tests:
```bash
make test
```

## 🚢 Deployment

### Backend Deployment (Cloud Run)

```bash
cd backend
gcloud run deploy ppe-detection-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars GCP_PROJECT_ID=your-project-id
```

### Frontend Deployment (Cloud Run or GCS)

Build:
```bash
cd frontend
npm run build
```

Deploy to Cloud Run:
```bash
gcloud run deploy ppe-detection-ui \
  --source dist \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## 📊 Performance Targets

- **End-to-end Latency**: < 500ms
- **Target FPS**: 5 (configurable)
- **Batch Size**: 8 (configurable)
- **Memory**: ~500MB

## 🔐 Security Notes

- Vertex AI endpoints are never exposed publicly
- Backend uses service account authentication
- All communication is over HTTPS/WSS in production
- No ML models are stored on the frontend

## 🐛 Troubleshooting

### FFmpeg Not Found
```bash
# Install FFmpeg
Ubuntu/Debian: sudo apt-get install ffmpeg
macOS: brew install ffmpeg
```

### Port Already in Use
```bash
# Change port in backend/.env
PORT=8001

# Or kill the process
lsof -ti:8000 | xargs kill -9
```

### WebSocket Connection Failed
- Ensure backend is running: `make dev-backend`
- Check firewall settings
- Verify `VITE_API_URL` in frontend/.env

### Vertex AI Connection Issues
- Verify GCP credentials: `gcloud auth application-default login`
- Check project ID: `gcloud config get-value project`
- Ensure Vertex AI API is enabled in GCP Console

## 📝 Future Enhancements

- RTSP camera ingestion
- Person tracking (ID persistence)
- Edge inference support
- Multi-stream dashboard
- Historical analytics and reports
- Redis-based state for horizontal scaling

## 📄 License

MIT

## 👥 Support

For issues and questions, please refer to the documentation or create an issue in the repository.

---

**Happy PPE detecting! 🦺👷**

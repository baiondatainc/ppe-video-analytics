# ⚡ Quick Start Guide

Get the PPE Detection Platform running in 5 minutes!

## Prerequisites

- Python 3.10+
- Node.js 16+
- FFmpeg
- Google Cloud Account (optional for MVP)

## One-Command Setup

```bash
cd /home/siva/work/codebase/ppe/video-analytics
make full-setup
```

This will:
1. Install `uv` package manager
2. Create Python virtual environment
3. Install backend dependencies
4. Install frontend dependencies
5. Setup Google Cloud authentication

## Running the App

### Terminal 1: Start Backend

```bash
make dev-backend
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Terminal 2: Start Frontend

```bash
make dev-frontend
```

Expected output:
```
VITE v5.0.7  ready in XXX ms

➜  Local:   http://localhost:5173/
```

### Terminal 3: Access the App

Open your browser and go to:
```
http://localhost:5173
```

## Using the Application

### 1. Create a Test Video

```bash
# Create a 10-second test video
ffmpeg -f lavfi -i testsrc=size=640x640:duration=10 \
        -f lavfi -i sine=frequency=440:duration=10 \
        /tmp/test.mp4

# Or use an existing video file
```

### 2. Configure Stream

In the web app:
1. Select "Upload File"
2. Enter video path: `/tmp/test.mp4`
3. Set FPS: `2` (for faster processing)
4. Resolution: `640x640`
5. Click "Start Stream"

### 3. View Live Stream

- Watch the canvas render frames
- See detected objects in real-time
- View PPE status (Compliant/Violation)
- Monitor FPS and latency
- Check alert history

## Troubleshooting

### Backend won't start

```bash
# Check if port is in use
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use different port
PORT=8001 make dev-backend
```

### Frontend won't start

```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules
rm -rf frontend/node_modules

# Reinstall
cd frontend && npm install
```

### FFmpeg not found

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows (PowerShell)
choco install ffmpeg
```

### WebSocket connection failed

1. Make sure backend is running: `make dev-backend`
2. Check browser console for errors (F12)
3. Verify frontend API URL in `frontend/.env`:
   ```
   VITE_API_URL=http://localhost:8000
   ```

## API Endpoints

Try these in your terminal:

```bash
# Health check
curl http://localhost:8000/health

# Create stream
curl -X POST http://localhost:8000/streams/create \
  -H "Content-Type: application/json" \
  -d '{
    "source_type": "file",
    "source_path": "/tmp/test.mp4",
    "fps": 2,
    "resolution": "640x640"
  }'

# Interactive API docs
# Open http://localhost:8000/docs in your browser
```

## Using with Google Cloud (Optional)

If you have a Vertex AI endpoint:

1. Set environment variables in `backend/.env`:
   ```
   GCP_PROJECT_ID=your-project-id
   VERTEX_ENDPOINT_ID=your-endpoint-id
   ```

2. Authenticate:
   ```bash
   make gcloud-auth
   make gcloud-app-credentials
   ```

3. Restart backend:
   ```bash
   make dev-backend
   ```

## Docker Setup (Alternative)

Run everything in Docker:

```bash
docker-compose up
```

Then open `http://localhost:3000`

To stop:
```bash
docker-compose down
```

## Common Tasks

### Run Tests

```bash
make test
```

### Check Installation

```bash
make verify
```

### Clean Everything

```bash
make clean
```

### View Documentation

- Architecture: `ARCHITECTURE.md`
- Deployment: `DEPLOYMENT.md`
- Development: `DEVELOPMENT.md`
- API Docs: `http://localhost:8000/docs`

## Next Steps

1. ✅ App is running
2. 📹 Create test video
3. 🎬 Start a stream
4. 👀 Watch live detection
5. 📊 Explore API endpoints
6. 🔧 Customize settings
7. 🚀 Deploy to cloud (see `DEPLOYMENT.md`)

## Environment Variables

### Backend (`backend/.env`)

```env
# Google Cloud
GCP_PROJECT_ID=your-project-id
GCP_REGION=us-central1
VERTEX_ENDPOINT_ID=your-endpoint-id

# Server
PORT=8000
BATCH_SIZE=8
CONFIDENCE_THRESHOLD=0.5
LOG_LEVEL=INFO
DEBUG=False
```

### Frontend (`frontend/.env`)

```env
VITE_API_URL=http://localhost:8000
```

## File Structure

```
video-analytics/
├── backend/
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── services/      # Business logic
│   │   ├── workers/       # Background tasks
│   │   ├── models/        # Data schemas
│   │   ├── state/         # State management
│   │   └── main.py        # App entry point
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile          # Container image
├── frontend/
│   ├── src/
│   │   ├── views/         # Pages
│   │   ├── components/    # UI components
│   │   ├── store/         # Pinia state
│   │   ├── services/      # API client
│   │   └── main.ts        # App entry point
│   ├── package.json        # Node dependencies
│   └── Dockerfile          # Container image
├── Makefile                # Build targets
├── docker-compose.yml      # Multi-container setup
├── README.md               # Full documentation
└── ARCHITECTURE.md         # System design
```

## Tips & Tricks

### Faster Development

1. Use `npm run dev` instead of `make dev-frontend`
2. Use `uvicorn app.main:app --reload` instead of `make dev-backend`
3. Use `make dev-setup` for faster initial setup

### Performance Tuning

1. Reduce FPS for faster processing
2. Reduce resolution for faster inference
3. Increase batch size for better throughput

### Debugging

1. Open `http://localhost:8000/docs` for API testing
2. Use browser DevTools (F12) to inspect WebSocket messages
3. Check backend logs for errors
4. Set `DEBUG=True` in `backend/.env`

## Support

Got stuck? Check these files:

- **Setup Issues**: `DEVELOPMENT.md`
- **API Problems**: `http://localhost:8000/docs`
- **Deployment**: `DEPLOYMENT.md`
- **Architecture**: `ARCHITECTURE.md`

---

**That's it! Enjoy detecting PPE in real-time! 🦺👷**

Happy Coding! 🚀

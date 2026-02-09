# Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Browser                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │            Vue.js 3 + TypeScript SPA                 │   │
│  │  ┌──────────────────────────────────────────────┐    │   │
│  │  │ SetupView: Stream Configuration               │    │   │
│  │  │  - Source type selector                       │    │   │
│  │  │  - FPS/Resolution config                      │    │   │
│  │  └──────────────────────────────────────────────┘    │   │
│  │  ┌──────────────────────────────────────────────┐    │   │
│  │  │ StreamView: Live Monitoring                   │    │   │
│  │  │  - HTML5 Canvas rendering                     │    │   │
│  │  │  - WebSocket message handling                 │    │   │
│  │  │  - Alert display                              │    │   │
│  │  │  - Metrics dashboard                          │    │   │
│  │  └──────────────────────────────────────────────┘    │   │
│  │  ┌──────────────────────────────────────────────┐    │   │
│  │  │ Pinia Store: State Management                 │    │   │
│  │  │  - Current stream state                       │    │   │
│  │  │  - Frame buffer                               │    │   │
│  │  │  - Detection results                          │    │   │
│  │  └──────────────────────────────────────────────┘    │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────┬──────────────────────────────────┬──────────────┘
             │ HTTPS                            │ WebSocket
             │ (REST API calls)                 │ (Live frames)
             ▼                                  ▼
┌─────────────────────────────────────────────────────────────┐
│               FastAPI Backend (Python)                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ API Layer (/api)                                      │   │
│  │  ├── /streams/create - Create new stream             │   │
│  │  ├── /streams/{id}/stop - Stop stream                │   │
│  │  ├── /streams/{id} - Get stream state                │   │
│  │  ├── /streams/ws/{id} - WebSocket endpoint           │   │
│  │  └── /health - Health check                          │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Services Layer                                        │   │
│  │  ├── VideoService: FFmpeg frame extraction           │   │
│  │  ├── InferenceService: Batch inference orchestration │   │
│  │  ├── VertexClient: Vertex AI integration             │   │
│  │  └── PPERuleEngine: Compliance evaluation            │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Workers Layer                                         │   │
│  │  └── FrameWorker: Async frame processing             │   │
│  │      - Extract frames                                │   │
│  │      - Batch handling                                │   │
│  │      - Inference calls                               │   │
│  │      - WebSocket emission                            │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ State Management (/state)                             │   │
│  │  └── StreamStateManager: In-memory stream state       │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────┬──────────────────────────────────────────────────┘
             │ Internal SDK calls
             ▼
┌─────────────────────────────────────────────────────────────┐
│         Google Cloud Vertex AI (Inference)                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Private Endpoint                                      │   │
│  │  - GPU acceleration                                  │   │
│  │  - Object detection model                            │   │
│  │  - Classes: person, helmet, vest                     │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow Diagrams

### Stream Creation Flow

```
Frontend                Backend                 Vertex AI
   │                       │                        │
   │──Create Stream──────→ │                        │
   │                       ├─Create stream state    │
   │                       ├─Start frame worker     │
   │                       │                        │
   │←─Stream ID──────────  │                        │
   │                       │                        │
   │                       ├─Extract frames        │
   │                       ├─Convert to JPEG       │
   │──Connect WebSocket──→ │                        │
   │                       ├─Batch frames          │
   │                       ├──Run Inference────────→
   │                       │                        │
   │                       │←─Detections──────────  │
   │                       ├─Evaluate PPE rules    │
   │                       ├─Generate message      │
   │←─WebSocket message──  │                        │
   │  (frame + detections) │                        │
   │                       │                        │
```

### Frame Processing Pipeline

```
1. FFmpeg Extraction (VideoService)
   Input: Video file/GCS path
   Process: ffmpeg -i input -vf fps=N,scale=WxH
   Output: Raw frames (numpy array)

2. JPEG Encoding (VideoService)
   Input: Frame (numpy array)
   Process: cv2.imencode(".jpg", frame)
   Output: JPEG bytes

3. Batching (FrameWorker)
   Input: JPEG bytes
   Process: Accumulate N frames in buffer
   Output: Batch of JPEG bytes

4. Inference (InferenceService)
   Input: Batch of JPEG bytes
   Process: Call Vertex AI endpoint
   Output: List of detections

5. PPE Evaluation (PPERuleEngine)
   Input: Detections
   Process: Check person/helmet/vest presence
   Output: PPEStatus + violation count

6. WebSocket Emission (FrameWorker)
   Input: Frame + detections + status
   Process: Encode to base64 + JSON
   Output: WebSocket message to frontend
```

## Component Responsibilities

### Frontend Components

#### SetupView
- Displays form for stream configuration
- Validates user input
- Creates stream via API
- Navigates to StreamView on success

#### StreamView
- Displays live canvas with detections
- Shows PPE status panel
- Lists current detections
- Displays alert log
- Shows stream metrics (FPS, latency)

#### Pinia Store (streamStore)
- Manages stream state
- Handles WebSocket connection
- Processes received messages
- Renders detections on canvas
- Manages alert history

### Backend Components

#### API Layer (api/)
- Accepts stream creation requests
- Handles WebSocket connections
- Provides state queries
- Implements health checks

#### Services Layer (services/)
- **VideoService**: Extracts frames from video using FFmpeg
- **InferenceService**: Orchestrates batch inference
- **VertexClient**: Communicates with Vertex AI
- **PPERuleEngine**: Evaluates PPE compliance rules

#### Workers Layer (workers/)
- **FrameWorker**: Continuous stream processing
  - Extracts frames
  - Manages batching
  - Calls inference
  - Emits WebSocket messages

#### State Layer (state/)
- **StreamStateManager**: Tracks active streams
- Maintains stream metadata
- Tracks frame counts and violations

## Data Models

### Stream State
```json
{
  "stream_id": "uuid",
  "status": "STARTING|RUNNING|STOPPING|STOPPED|ERROR",
  "fps": 5,
  "batch_size": 8,
  "active_violations": 2,
  "source_type": "file|gcs",
  "source_path": "/path/to/video",
  "created_at": 1234567890.123,
  "frame_count": 1050,
  "violation_count": 25
}
```

### Detection
```json
{
  "class_name": "helmet|vest|person",
  "confidence": 0.95,
  "bbox": [x1, y1, x2, y2]
}
```

### WebSocket Message
```json
{
  "frame": "base64-jpeg-string",
  "detections": [
    {
      "class_name": "person",
      "confidence": 0.95,
      "bbox": [100, 150, 300, 450]
    }
  ],
  "ppe_status": "HELMET_VIOLATION",
  "latency_ms": 145,
  "fps": 5.2,
  "timestamp": 1234567890.123
}
```

## Performance Characteristics

| Metric | Target | Notes |
|--------|--------|-------|
| End-to-end latency | < 500ms | From frame extraction to WebSocket |
| FPS | 5-30 | Configurable |
| Frame resolution | 320-720px | Configurable |
| Batch size | 8 | Tunable |
| Memory per stream | ~100-200MB | Depends on resolution |
| Concurrent streams | 1-10 | Limited by Vertex AI quota |

## Scaling Considerations

### Current (MVP)
- Single backend instance
- In-memory state
- No persistence
- No load balancing

### Future Enhancements
- Multiple backend instances
- Redis for distributed state
- Persistent database (Firestore)
- Load balancer (Cloud Load Balancing)
- Stream queue (Cloud Tasks)
- Caching layer (Cloud CDN)

## Security Model

### Authentication
- No authentication required for MVP
- Can add IAM service account for production
- Consider API key or OAuth2

### Authorization
- No authorization in MVP
- All endpoints public
- Add rate limiting for production

### Data Protection
- No sensitive data stored
- Vertex AI credentials in backend only
- HTTPS/WSS in production

## Error Handling

### Frontend
- API call failures show user message
- WebSocket disconnection triggers reconnect logic
- Validation errors displayed in form

### Backend
- Invalid requests return 400/422
- Stream not found returns 404
- Internal errors return 500 with logs
- Graceful degradation on Vertex AI failure (mock mode)

## Logging and Monitoring

### Backend Logs
- Stream lifecycle events
- Frame extraction progress
- Inference calls and latency
- PPE rule evaluations
- WebSocket connections/disconnections

### Metrics to Track
- Requests per minute
- Average latency
- Error rate
- Concurrent streams
- Frames per stream
- Violations detected

## Development Workflow

```
1. Clone repo
2. make full-setup
3. make gcloud-auth
4. make dev-backend (terminal 1)
5. make dev-frontend (terminal 2)
6. Open http://localhost:5173
7. Test functionality
8. Commit changes
9. Push to repo
```

## Testing Strategy

### Unit Tests
- API endpoint tests
- State management tests
- PPE rule evaluation tests
- Service layer tests

### Integration Tests
- Full stream creation flow
- WebSocket communication
- Vertex AI inference (mocked)

### Manual Testing
- Test with sample video
- Verify real-time updates
- Check alert generation
- Monitor performance

---

For more details, see README.md, DEPLOYMENT.md, and DEVELOPMENT.md

# 🔧 Development Guide

## Environment Setup

### macOS

```bash
# Install Homebrew dependencies
brew install python@3.10 node ffmpeg

# Set Python 3.10 as default
alias python=python3.10

# Install uv
pip install uv

# Install Google Cloud SDK
brew install --cask google-cloud-sdk
gcloud init
```

### Linux (Ubuntu/Debian)

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install -y python3.10 python3-pip nodejs npm ffmpeg

# Install uv
pip install uv

# Install Google Cloud SDK
curl https://sdk.cloud.google.com | bash
exec -l $SHELL
gcloud init
```

### Windows (PowerShell)

```powershell
# Install with Chocolatey
choco install python nodejs ffmpeg

# Install uv
pip install uv

# Install Google Cloud SDK
(New-Object Net.WebServiceProxy -ArgumentList ('http://sdk.cloud.google.com')).CreateObjRef([type]::GetTypeFromProgID('Shell.Users')).Invoke('Open')
```

## Common Issues and Solutions

### 1. FFmpeg Not Found

**Error**: `FFmpeg not found or not in PATH`

**Solution**:
```bash
# Check if installed
ffmpeg -version

# Install if missing
# macOS
brew install ffmpeg

# Linux
sudo apt-get install ffmpeg

# Windows
choco install ffmpeg
```

### 2. Port Already in Use

**Error**: `Address already in use`

**Solution**:
```bash
# Find process using port 8000
lsof -ti:8000

# Kill the process
kill -9 <PID>

# Or use a different port
PORT=8001 make dev-backend
```

### 3. Python Version Mismatch

**Error**: `Python 3.10+ required`

**Solution**:
```bash
# Check Python version
python --version

# Use uv to manage Python
uv python install 3.10

# Or create venv with specific version
python3.10 -m venv venv
source venv/bin/activate
```

### 4. Dependencies Not Installing

**Error**: `pip install failed` or `ModuleNotFoundError`

**Solution**:
```bash
# Clear cache and reinstall
rm -rf backend/.venv
pip cache purge
make backend-deps

# Or manually
cd backend
uv venv .venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### 5. WebSocket Connection Failed

**Error**: `WebSocket connection failed` or `ECONNREFUSED`

**Solution**:
```bash
# 1. Ensure backend is running
make dev-backend

# 2. Check if port 8000 is accessible
curl http://localhost:8000/health

# 3. Check frontend API URL
# Edit frontend/.env:
VITE_API_URL=http://localhost:8000

# 4. Check CORS in backend logs
# Should see: "WebSocket connected" in browser console
```

### 6. Google Cloud Authentication Failed

**Error**: `Google Cloud credentials not found`

**Solution**:
```bash
# Authenticate with Google Cloud
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Setup application default credentials
gcloud auth application-default login

# Verify
gcloud auth list
gcloud config list
```

### 7. Module Import Errors

**Error**: `ModuleNotFoundError: No module named 'XXX'`

**Solution**:
```bash
# Ensure virtual environment is activated
source backend/.venv/bin/activate

# Check installed packages
pip list

# Reinstall requirements
pip install -r requirements.txt

# For frontend
cd frontend
npm install
```

### 8. Node.js/npm Issues

**Error**: `npm ERR!` or module not found

**Solution**:
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules
rm -rf node_modules package-lock.json

# Reinstall
cd frontend
npm install
```

### 9. Vite Build Errors

**Error**: `vite compilation failed` or `TypeScript error`

**Solution**:
```bash
# Check TypeScript errors
cd frontend
npm run type-check

# Clear Vite cache
rm -rf frontend/.vite

# Rebuild
npm run build
```

### 10. Backend Startup Errors

**Error**: `ASGI application failed to start`

**Solution**:
```bash
# Check syntax
python app/main.py

# Check for circular imports
python -c "import app.main"

# View detailed error logs
python -m uvicorn app.main:app --reload --log-level debug
```

## Debugging Tips

### Backend Debugging

**Enable Debug Mode**
```bash
# Edit backend/.env
DEBUG=True
LOG_LEVEL=DEBUG

# Or run with debug flag
python -m uvicorn app.main:app --reload --log-level debug
```

**View API Documentation**
```
http://localhost:8000/docs        # Swagger UI
http://localhost:8000/redoc       # ReDoc
```

**Test Endpoints**
```bash
# Health check
curl http://localhost:8000/health

# Create stream
curl -X POST http://localhost:8000/streams/create \
  -H "Content-Type: application/json" \
  -d '{"source_type":"file","source_path":"/tmp/test.mp4","fps":5,"resolution":"640x640"}'

# Get stream
curl http://localhost:8000/streams/{stream_id}

# Stop stream
curl -X POST http://localhost:8000/streams/{stream_id}/stop
```

### Frontend Debugging

**Browser DevTools**
- Open Chrome DevTools (F12)
- Check Console for errors
- Check Network tab for API calls
- Check WebSocket connections

**Enable Debug Logging**
```typescript
// In frontend/src/services/api.ts
import.meta.env.DEBUG = true
```

**Test WebSocket**
```javascript
// In browser console
const ws = new WebSocket('ws://localhost:8000/streams/ws/test-id');
ws.onopen = () => console.log('Connected');
ws.onmessage = (e) => console.log('Message:', e.data);
ws.onerror = (e) => console.error('Error:', e);
```

## Performance Profiling

### Backend Profiling

```python
# Use cProfile
python -m cProfile -s cumulative app/main.py

# Or in code
import cProfile
cProfile.run('some_function()')
```

### Frontend Profiling

1. Open Chrome DevTools
2. Go to Performance tab
3. Record and analyze
4. Check for long tasks and memory leaks

## Testing

### Unit Tests

```bash
# Run all tests
make test

# Run specific test
cd backend
python -m pytest tests.py::test_health_check -v

# With coverage
python -m pytest --cov=app tests.py
```

### Manual API Testing

```bash
# Create test video (requires ffmpeg)
ffmpeg -f lavfi -i testsrc=size=640x640:duration=10 -f lavfi -i sine=frequency=440:duration=10 /tmp/test.mp4

# Start stream and test
curl -X POST http://localhost:8000/streams/create \
  -H "Content-Type: application/json" \
  -d '{"source_type":"file","source_path":"/tmp/test.mp4","fps":2,"resolution":"640x640"}'
```

## Code Organization Best Practices

### Backend Structure

```
backend/app/
├── api/              # API routes and endpoints
├── models/           # Data schemas (Pydantic)
├── services/         # Business logic
│   ├── inference_service.py
│   ├── ppe_rules.py
│   ├── vertex_client.py
│   └── video_service.py
├── state/            # State management
├── workers/          # Background tasks
└── main.py           # FastAPI app
```

### Frontend Structure

```
frontend/src/
├── router/           # Vue Router
├── store/            # Pinia state
├── services/         # API services
├── views/            # Page components
├── components/       # Reusable components
└── main.ts           # Entry point
```

## Useful Make Targets

```bash
make help              # Show all targets
make install-uv        # Install uv
make setup-env         # Create venv
make backend-deps      # Install backend deps
make frontend-deps     # Install frontend deps
make gcloud-auth       # Setup Google Cloud
make dev-backend       # Run backend
make dev-frontend      # Run frontend
make test              # Run tests
make clean             # Clean up
make verify            # Check all tools
```

## Development Workflow

1. **Setup**
   ```bash
   make full-setup
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/my-feature
   ```

3. **Run Services**
   ```bash
   # Terminal 1
   make dev-backend

   # Terminal 2
   make dev-frontend
   ```

4. **Test Changes**
   ```bash
   # Backend tests
   cd backend && python -m pytest

   # Frontend tests
   cd frontend && npm run type-check
   ```

5. **Commit and Push**
   ```bash
   git add .
   git commit -m "feat: add my feature"
   git push origin feature/my-feature
   ```

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vue.js 3 Guide](https://vuejs.org/)
- [Google Cloud Documentation](https://cloud.google.com/docs)
- [Python Best Practices](https://pep8.org/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

---

Need more help? Check the main README.md or DEPLOYMENT.md files.

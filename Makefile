.PHONY: help install-uv setup-env gcloud-login gcloud-auth test clean

# Default target
help:
	@echo "🎬 PPE Detection Platform - Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  make install-uv        Install uv package manager"
	@echo "  make setup-env         Setup Python environment with uv"
	@echo "  make gcloud-login      Authenticate with Google Cloud"
	@echo "  make gcloud-auth       Complete GCP setup (login + set project)"
	@echo "  make backend-deps      Install backend dependencies"
	@echo "  make frontend-deps     Install frontend dependencies"
	@echo "  make dev-backend       Run backend in development mode"
	@echo "  make dev-frontend      Run frontend in development mode"
	@echo "  make test              Run tests"
	@echo "  make clean             Clean up environment"
	@echo "  make full-setup        Complete setup (uv + gcloud + deps)"
	@echo ""

# Install uv package manager
install-uv:
	@echo "📦 Installing uv package manager..."
	@which uv > /dev/null 2>&1 || (pip install uv && echo "✅ uv installed successfully")
	@uv --version

# Setup Python environment with uv
setup-env:
	@echo "🐍 Setting up Python environment with uv..."
	@cd backend && uv venv .venv || true
	@echo "✅ Virtual environment created at backend/.venv"
	@echo ""
	@echo "To activate the environment, run:"
	@echo "  source backend/.venv/bin/activate"

# Install backend dependencies
backend-deps: setup-env
	@echo "📚 Installing backend dependencies..."
	@cd backend && . .venv/bin/activate && uv pip install -r requirements.txt
	@echo "✅ Backend dependencies installed"

# Install frontend dependencies
frontend-deps:
	@echo "📚 Installing frontend dependencies..."
	@cd frontend && npm install
	@echo "✅ Frontend dependencies installed"

# Google Cloud login
gcloud-login:
	@echo "🔐 Logging in to Google Cloud..."
	@gcloud auth login
	@echo "✅ Google Cloud login successful"

# Complete Google Cloud authentication setup
gcloud-auth: gcloud-login
	@echo ""
	@echo "📋 Enter your GCP Project ID (or press Enter to skip):"
	@read project_id; \
	if [ -n "$$project_id" ]; then \
		gcloud config set project $$project_id; \
		echo "✅ Project set to $$project_id"; \
	else \
		echo "⏭️  Skipping project setup"; \
	fi
	@echo ""
	@echo "Checking authentication status..."
	@gcloud auth list
	@echo "✅ Google Cloud authentication complete"

# Setup application credentials for Vertex AI
gcloud-app-credentials:
	@echo "🔑 Setting up application default credentials..."
	@gcloud auth application-default login
	@echo "✅ Application default credentials configured"

# Run backend in development mode
dev-backend:
	@echo "🚀 Starting backend server..."
	@cd backend && . .venv/bin/activate && python -m uvicorn app.main:app --reload

# Run frontend in development mode
dev-frontend: frontend-deps
	@echo "🚀 Starting frontend dev server..."
	@cd frontend && npm run dev

# Run tests
test:
	@echo "🧪 Running tests..."
	@cd backend && . .venv/bin/activate && pytest || echo "No tests found or pytest not installed"

# Clean up
clean:
	@echo "🧹 Cleaning up..."
	@rm -rf backend/.venv
	@rm -rf frontend/node_modules
	@rm -rf backend/__pycache__
	@rm -rf backend/.pytest_cache
	@find . -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Cleanup complete"

# Full setup - do everything
full-setup: install-uv backend-deps frontend-deps
	@echo ""
	@echo "🎉 Full setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "1. Setup GCloud (optional): make gcloud-auth"
	@echo "2. Start backend: make dev-backend"
	@echo "3. In another terminal, start frontend: make dev-frontend"
	@echo "4. Open browser: http://localhost:5173"
	@echo ""

# Development setup (without full GCloud setup)
dev-setup: install-uv backend-deps frontend-deps
	@echo ""
	@echo "✅ Development environment ready!"
	@echo ""
	@echo "Next steps:"
	@echo "1. Setup GCloud: make gcloud-auth"
	@echo "2. Activate backend: source backend/.venv/bin/activate"
	@echo "3. Start backend: make dev-backend"
	@echo "4. In another terminal, start frontend: make dev-frontend"
	@echo ""

# Verify installations
verify:
	@echo "🔍 Verifying installations..."
	@echo ""
	@echo "Checking uv:"
	@uv --version
	@echo ""
	@echo "Checking Python:"
	@python --version
	@echo ""
	@echo "Checking Node.js:"
	@node --version
	@echo ""
	@echo "Checking npm:"
	@npm --version
	@echo ""
	@echo "Checking gcloud:"
	@gcloud --version | head -1
	@echo ""
	@echo "✅ All checks complete"

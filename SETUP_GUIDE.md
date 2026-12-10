# 🚀 BharatGov AI - Complete Setup Guide

This guide will help you set up and run the BharatGov AI application on your local machine.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start (5 Minutes)](#quick-start-5-minutes)
3. [Detailed Setup](#detailed-setup)
4. [Environment Configuration](#environment-configuration)
5. [Database Setup](#database-setup)
6. [Running the Application](#running-the-application)
7. [Testing](#testing)
8. [Troubleshooting](#troubleshooting)
9. [Production Deployment](#production-deployment)

---

## ✅ Prerequisites

Before you begin, make sure you have the following installed:

### Required Software

| Software | Version | Download Link |
|----------|---------|---------------|
| **Python** | 3.11+ | https://www.python.org/downloads/ |
| **Node.js** | 18+ | https://nodejs.org/ |
| **Git** | Latest | https://git-scm.com/downloads |

### Optional Software

| Software | Purpose | Download Link |
|----------|---------|---------------|
| **PostgreSQL** | Local database (optional) | https://www.postgresql.org/download/ |
| **Tesseract OCR** | For scanned PDFs (optional) | https://github.com/tesseract-ocr/tesseract |
| **Docker** | Containerization (optional) | https://www.docker.com/products/docker-desktop |

### API Keys (At Least One Required)

- **Groq API Key** (Recommended - FREE) → https://console.groq.com/
- **OpenAI API Key** (Paid) → https://platform.openai.com/
- **Anthropic API Key** (Paid) → https://console.anthropic.com/

---

## ⚡ Quick Start (5 Minutes)

Follow these steps to get the app running quickly:

### Step 1: Clone the Repository

```bash
git clone https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra.git
cd bharatgov-ai
```

### Step 2: Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Create .env file
copy .env.example .env  # Windows
# Or
cp .env.example .env    # Linux/Mac

# Edit .env and add your Groq API key
# GROQ_API_KEY=your_groq_api_key_here
```

**Get Free Groq API Key:**
1. Visit https://console.groq.com/
2. Sign up for free account
3. Go to API Keys section
4. Create new API key
5. Copy and paste into .env file

### Step 4: Setup Frontend

```bash
# Open new terminal window
cd bharatgov-ai/frontend

# Install dependencies
npm install
```

### Step 5: Run the Application

```bash
# Terminal 1: Start Backend
cd bharatgov-ai/backend
python -m uvicorn app.main:app --reload

# Terminal 2: Start Frontend
cd bharatgov-ai/frontend
npm run dev
```

### Step 6: Access the Application

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

🎉 **Done! You can now upload PDFs and start using the app!**

---

## 📖 Detailed Setup

### 1. System Requirements

**Minimum Requirements:**
- **CPU:** 2 cores
- **RAM:** 4 GB
- **Storage:** 2 GB free space
- **OS:** Windows 10/11, macOS 10.15+, Ubuntu 20.04+

**Recommended Requirements:**
- **CPU:** 4+ cores
- **RAM:** 8+ GB
- **Storage:** 5+ GB free space
- **Internet:** Stable connection for API calls

### 2. Installing Python Dependencies

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# Verify installation
python -c "import fastapi; print(f'FastAPI: {fastapi.__version__}')"
python -c "import langchain; print(f'LangChain: {langchain.__version__}')"
```

**Common Issues:**
- If `pip install` fails, try: `pip install --no-cache-dir -r requirements.txt`
- On Windows, if you get SSL errors: `pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt`

### 3. Installing Node.js Dependencies

```bash
cd frontend

# Install dependencies
npm install

# If npm install is slow, use:
npm install --legacy-peer-deps

# Verify installation
npm list react
npm list typescript
```

**Common Issues:**
- If `npm install` fails, delete `node_modules` and `package-lock.json`, then try again
- Use Node.js version 18 or 20 (avoid 21+)

### 4. Installing Optional Dependencies

#### Tesseract OCR (For Scanned PDFs)

**Windows:**
1. Download installer: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer
3. Add to PATH or set in .env:
   ```env
   TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
   ```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install tesseract-ocr
sudo apt install tesseract-ocr-hin tesseract-ocr-mar  # Hindi & Marathi
```

**macOS:**
```bash
brew install tesseract
brew install tesseract-lang  # All languages
```

#### PostgreSQL (Optional - For Production)

**Windows:**
1. Download: https://www.postgresql.org/download/windows/
2. Run installer
3. Set password for `postgres` user
4. Create database:
   ```sql
   CREATE DATABASE bharatgov_ai;
   ```

**Linux:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo -u postgres createdb bharatgov_ai
```

**macOS:**
```bash
brew install postgresql
brew services start postgresql
createdb bharatgov_ai
```

---

## 🔧 Environment Configuration

### Backend Environment Variables

Create `backend/.env` file:

```env
# ═══════════════════════════════════════════════════════════
# LLM CONFIGURATION (Choose ONE)
# ═══════════════════════════════════════════════════════════

# Option 1: Groq (Recommended - FREE, Fast)
GROQ_API_KEY=gsk_your_groq_api_key_here
LLM_PROVIDER=groq

# Option 2: OpenAI (Paid)
# OPENAI_API_KEY=sk-your_openai_key_here
# LLM_PROVIDER=openai

# Option 3: Anthropic Claude (Paid)
# ANTHROPIC_API_KEY=sk-ant-your_anthropic_key_here
# LLM_PROVIDER=anthropic

# Option 4: Google Gemini (Free tier available)
# GOOGLE_API_KEY=your_google_api_key_here
# LLM_PROVIDER=gemini

# ═══════════════════════════════════════════════════════════
# DATABASE CONFIGURATION (Optional)
# ═══════════════════════════════════════════════════════════

# Local PostgreSQL
# DATABASE_URL=postgresql://postgres:password@localhost:5432/bharatgov_ai

# Supabase (Recommended for production)
# SUPABASE_URL=https://your-project.supabase.co
# SUPABASE_KEY=your_supabase_anon_key

# ═══════════════════════════════════════════════════════════
# APPLICATION SETTINGS
# ═══════════════════════════════════════════════════════════

# Application
APP_NAME=BharatGov AI
APP_VERSION=1.0.0
DEBUG=true

# Server
HOST=0.0.0.0
PORT=8000

# CORS (Adjust if frontend runs on different port)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# ═══════════════════════════════════════════════════════════
# FILE STORAGE
# ═══════════════════════════════════════════════════════════

UPLOAD_DIR=./data/uploads
MAX_FILE_SIZE=10485760  # 10MB in bytes

# ═══════════════════════════════════════════════════════════
# OCR CONFIGURATION (Optional)
# ═══════════════════════════════════════════════════════════

# Windows
# TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe

# Linux/Mac
# TESSERACT_CMD=/usr/bin/tesseract

TESSERACT_LANGUAGES=eng+hin+mar

# ═══════════════════════════════════════════════════════════
# VECTOR DATABASE
# ═══════════════════════════════════════════════════════════

VECTOR_DB_PATH=./data/faiss_index
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=512
CHUNK_OVERLAP=50

# ═══════════════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════════════

LOG_LEVEL=INFO
LOG_FILE=./logs/app.log

# ═══════════════════════════════════════════════════════════
# RATE LIMITING (Optional)
# ═══════════════════════════════════════════════════════════

RATE_LIMIT_ENABLED=false
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=3600  # 1 hour in seconds
```

### Frontend Environment Variables

Create `frontend/.env` file:

```env
# API Backend URL
VITE_API_URL=http://localhost:8000

# App Configuration
VITE_APP_NAME=BharatGov AI
VITE_APP_VERSION=1.0.0

# Features
VITE_ENABLE_CHAT=true
VITE_ENABLE_ELIGIBILITY=true
VITE_ENABLE_REPORTS=true

# File Upload
VITE_MAX_FILE_SIZE=10485760  # 10MB
VITE_ALLOWED_FILE_TYPES=.pdf

# Default Language
VITE_DEFAULT_LANGUAGE=en
```

---

## 💾 Database Setup

### Option 1: Run Without Database (Simplest)

The app works without a database in **degraded mode**:
- ✅ PDF extraction works
- ✅ Chat/Q&A works
- ✅ Eligibility checking works
- ❌ No data persistence
- ❌ No conversation history

**No setup needed - just run the app!**

### Option 2: Local PostgreSQL

```bash
# 1. Install PostgreSQL (see above)

# 2. Create database
psql -U postgres
CREATE DATABASE bharatgov_ai;
\q

# 3. Update .env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/bharatgov_ai

# 4. Run migrations
cd backend
alembic upgrade head
```

### Option 3: Supabase (Recommended for Production)

```bash
# 1. Create account at https://supabase.com (FREE tier available)

# 2. Create new project

# 3. Get connection details:
#    - Project URL: https://your-project.supabase.co
#    - API Key: (anon public key)

# 4. Update .env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.[YOUR-PROJECT].supabase.co:5432/postgres

# 5. Run migrations
cd backend
alembic upgrade head
```

---

## ▶️ Running the Application

### Method 1: Manual (Two Terminals)

**Terminal 1 - Backend:**
```bash
cd bharatgov-ai/backend

# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd bharatgov-ai/frontend

# Run development server
npm run dev
```

### Method 2: Using Scripts

Create `run.sh` (Linux/Mac) or `run.bat` (Windows):

**run.sh:**
```bash
#!/bin/bash

# Start backend in background
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload &
BACKEND_PID=$!

# Start frontend in background
cd ../frontend
npm run dev &
FRONTEND_PID=$!

echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo "Press Ctrl+C to stop both servers"

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID" EXIT
wait
```

**run.bat (Windows):**
```batch
@echo off
echo Starting BharatGov AI...

start "Backend" cmd /k "cd backend && venv\Scripts\activate && python -m uvicorn app.main:app --reload"
start "Frontend" cmd /k "cd frontend && npm run dev"

echo Both servers started!
echo Close the terminal windows to stop.
```

### Method 3: Docker (Optional)

```bash
# Build and run with Docker Compose
docker-compose up --build

# Stop
docker-compose down
```

### Accessing the Application

Once both servers are running:

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | Main web interface |
| **Backend API** | http://localhost:8000 | REST API |
| **API Documentation** | http://localhost:8000/docs | Swagger UI |
| **Alternative API Docs** | http://localhost:8000/redoc | ReDoc UI |
| **Health Check** | http://localhost:8000/api/v1/health | Server status |

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Run all tests
python test_setup.py
python test_pdf_processing.py
python test_text_cleaning.py
python test_extraction.py
python test_eligibility.py
python test_provisions.py
python test_discovery.py
python test_reports.py
python test_evaluation.py

# Check test results
# All tests should pass ✅
```

### Frontend Tests

```bash
cd frontend

# Type checking
npm run lint

# Build test
npm run build

# Run dev server
npm run dev
```

### Manual Testing

1. **Upload PDF:**
   - Go to http://localhost:3000
   - Drag and drop a PDF file
   - Wait for processing

2. **View Extraction:**
   - Check extracted data
   - Verify fields are correct

3. **Chat Interface:**
   - Switch to Chat tab
   - Ask questions about the document
   - Verify citations are shown

4. **Eligibility Check:**
   - Go to Eligibility section
   - Fill in profile details
   - Check eligibility result

---

## 🔧 Troubleshooting

### Common Issues

#### Issue 1: Backend won't start

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
cd backend
venv\Scripts\activate  # Make sure virtual environment is activated
pip install -r requirements.txt
```

#### Issue 2: Frontend won't start

**Error:** `Cannot find module 'react'`

**Solution:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

#### Issue 3: Database connection failed

**Error:** `Connection refused` or `password authentication failed`

**Solution:**
```bash
# Either remove DATABASE_URL from .env to run without database
# Or fix PostgreSQL connection:
# 1. Check PostgreSQL is running
# 2. Verify username/password in DATABASE_URL
# 3. Create database if it doesn't exist
```

#### Issue 4: LLM API errors

**Error:** `401 Unauthorized` or `API key not found`

**Solution:**
```bash
# 1. Check .env file has correct API key
# 2. Verify LLM_PROVIDER matches your key (groq/openai/anthropic)
# 3. Test API key at provider's website
# 4. Restart backend server after changing .env
```

#### Issue 5: Port already in use

**Error:** `Address already in use: 8000` or `3000`

**Solution:**
```bash
# Windows: Kill process on port
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac: Kill process on port
lsof -ti:8000 | xargs kill -9
```

#### Issue 6: CORS errors

**Error:** `Access-Control-Allow-Origin` error in browser

**Solution:**
```bash
# 1. Check CORS_ORIGINS in backend/.env includes frontend URL
# 2. Restart backend server
# 3. Clear browser cache
```

### Getting Help

If you're still stuck:

1. **Check logs:**
   - Backend: Terminal output or `backend/logs/app.log`
   - Frontend: Browser console (F12)

2. **Search issues:** https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/issues

3. **Create issue:** Include error message, OS, Python version

---

## 🚀 Production Deployment

### Quick Deploy Options

#### Option 1: Render + Vercel (Recommended - FREE)

**Backend (Render.com):**
1. Push code to GitHub
2. Connect to Render.com
3. Create Web Service
4. Set environment variables
5. Deploy automatically

**Frontend (Vercel):**
1. Connect to Vercel
2. Import from GitHub
3. Set `VITE_API_URL` to Render backend URL
4. Deploy automatically

**See [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) for detailed steps**

#### Option 2: Docker

```bash
# Build images
docker-compose -f docker-compose.prod.yml build

# Run containers
docker-compose -f docker-compose.prod.yml up -d
```

#### Option 3: Manual VPS

See [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) for detailed steps.

---

## 📚 Additional Resources

- **📖 User Guide:** [docs/USER_GUIDE.md](docs/USER_GUIDE.md)
- **🔧 Admin Guide:** [docs/ADMIN_GUIDE.md](docs/ADMIN_GUIDE.md)
- **💻 API Documentation:** [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)
- **🏗️ Architecture:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **🚀 Deployment:** [docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)
- **📊 Dashboard:** [DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md)

---

## ✅ Setup Checklist

Use this checklist to verify your setup:

- [ ] Python 3.11+ installed
- [ ] Node.js 18+ installed
- [ ] Repository cloned
- [ ] Backend virtual environment created
- [ ] Backend dependencies installed
- [ ] Frontend dependencies installed
- [ ] `.env` file created and configured
- [ ] At least one LLM API key configured
- [ ] Backend server starts without errors
- [ ] Frontend server starts without errors
- [ ] Can access http://localhost:3000
- [ ] Can access http://localhost:8000/docs
- [ ] Can upload a PDF file
- [ ] Can see extracted data
- [ ] Can chat with document

---

## 🎉 You're All Set!

Your BharatGov AI application is now ready to use!

**Next Steps:**
1. Upload a government recruitment PDF
2. Explore extracted information
3. Ask questions in English/Hindi/Marathi
4. Check eligibility with your profile
5. Generate reports in multiple formats

**Need Help?**
- 📖 Read the [User Guide](docs/USER_GUIDE.md)
- 🐛 Report bugs on [GitHub Issues](https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/issues)
- 💬 Ask questions in discussions

---

**Built with ❤️ for Indian Job Seekers**

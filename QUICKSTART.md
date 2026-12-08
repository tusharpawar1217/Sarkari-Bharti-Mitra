# BharatGov AI - Quick Start Guide

Get the application running in under 5 minutes.

---

## Prerequisites

- Python 3.11+
- PostgreSQL (or use Docker)
- Tesseract OCR (optional for OCR support)
- API key for at least one LLM provider (Groq recommended for free tier)

---

## Option 1: Docker (Recommended)

### Step 1: Clone and Configure
```bash
git clone https://github.com/yourusername/bharatgov-ai.git
cd bharatgov-ai

# Copy and configure environment
cp .env.example .env
```

### Step 2: Edit .env
Set at minimum:
```env
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key_here
```

Get a free Groq API key at: https://console.groq.com/keys

### Step 3: Start Services
```bash
docker-compose up -d
```

This starts:
- PostgreSQL on port 5432
- Redis on port 6379
- Backend API on port 8000
- Frontend on port 3000

### Step 4: Access the Application
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Frontend**: http://localhost:3000 (once implemented)

### Step 5: Test the API
```bash
# Check health
curl http://localhost:8000/health

# Or use the interactive Swagger UI at /docs
```

---

## Option 2: Local Development

### Step 1: Setup Backend
```bash
cd bharatgov-ai/backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy models
python -m spacy download en_core_web_sm
python -m spacy download xx_ent_wiki_sm
```

### Step 2: Setup Database

**Option A: Use Supabase (Free)**
1. Create account at https://supabase.com
2. Create a new project
3. Copy the connection details
4. Update `.env`:
```env
DATABASE_URL=postgresql://postgres:[password]@[host]:5432/postgres
SUPABASE_URL=https://[project-id].supabase.co
SUPABASE_ANON_KEY=your_anon_key
```

**Option B: Use Docker PostgreSQL**
```bash
docker run --name bharatgov-postgres \
  -e POSTGRES_USER=bharatgov \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=bharatgov_ai \
  -p 5432:5432 \
  -d postgres:16-alpine
```

Update `.env`:
```env
DATABASE_URL=postgresql://bharatgov:password@localhost:5432/bharatgov_ai
```

**Option C: Use Local PostgreSQL**
```bash
# Install PostgreSQL and create database
createdb bharatgov_ai

# Update .env with your connection string
```

### Step 3: Configure Environment
```bash
cd bharatgov-ai
cp .env.example .env

# Edit .env with your settings
```

Minimum required settings:
```env
# LLM Provider (choose one)
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/bharatgov_ai

# Optional: Tesseract for OCR
TESSERACT_CMD=/usr/bin/tesseract  # or C:\\Program Files\\Tesseract-OCR\\tesseract.exe
```

### Step 4: Run Backend
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### Step 5: Verify Installation
Open browser to:
- http://localhost:8000 - API info
- http://localhost:8000/docs - Interactive API documentation
- http://localhost:8000/health - Health check

---

## Get LLM API Keys (Free Options)

### Groq (Recommended - Fastest)
1. Visit: https://console.groq.com/keys
2. Sign up with Google/GitHub
3. Create API key
4. Add to `.env`: `GROQ_API_KEY=your_key`

### OpenAI (If you have credits)
1. Visit: https://platform.openai.com/api-keys
2. Create API key
3. Add to `.env`: `OPENAI_API_KEY=your_key`

### Google Gemini (Free tier available)
1. Visit: https://makersuite.google.com/app/apikey
2. Create API key
3. Add to `.env`: `GOOGLE_API_KEY=your_key`

---

## Install Tesseract OCR (Optional)

Needed for scanned PDF support with Marathi/Hindi.

### Windows
1. Download: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to default location
3. Update `.env`:
```env
TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe
```

### Mac
```bash
brew install tesseract tesseract-lang
```

### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin tesseract-ocr-mar
```

---

## Verify Everything Works

### 1. Health Check
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "database_connected": true,
  "vector_db_initialized": true,
  "llm_provider": "groq"
}
```

### 2. Test File Upload (Coming Soon)
Once implemented, you can upload a recruitment PDF:
```bash
curl -X POST "http://localhost:8000/api/v1/ingestion/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@recruitment_notice.pdf"
```

---

## Common Issues

### Database Connection Error
**Problem**: `Could not connect to database`

**Solution**:
1. Check PostgreSQL is running: `docker ps` or `pg_isready`
2. Verify DATABASE_URL in `.env`
3. Check firewall/network settings

### Module Not Found Errors
**Problem**: `ModuleNotFoundError: No module named 'app'`

**Solution**:
1. Make sure virtual environment is activated
2. Run `pip install -r requirements.txt` again
3. Run from `backend/` directory: `python -m uvicorn app.main:app`

### Tesseract Not Found
**Problem**: `TesseractNotFoundError`

**Solution**:
1. Install Tesseract (see above)
2. Update `TESSERACT_CMD` path in `.env`
3. For now, OCR is optional - basic PDF extraction will still work

### Port Already in Use
**Problem**: `Error: Address already in use`

**Solution**:
```bash
# Find process using port 8000
# Windows:
netstat -ano | findstr :8000
# Mac/Linux:
lsof -i :8000

# Kill the process or use different port
uvicorn app.main:app --port 8001
```

---

## Development Workflow

### Run Tests
```bash
cd backend
pytest tests/ -v
```

### Format Code
```bash
cd backend
black app/
isort app/
```

### Check Types
```bash
cd backend
mypy app/ --ignore-missing-imports
```

### View Logs
```bash
# Backend logs
tail -f backend/logs/app.log

# Docker logs
docker-compose logs -f backend
```

---

## Next Steps

1. ✅ Verify health check passes
2. ⏳ Wait for PDF processing implementation (Phase 1, Task #3)
3. ⏳ Test document upload endpoint
4. ⏳ Try Q&A chat (Phase 2)
5. ⏳ Test eligibility checker (Phase 3)

---

## Need Help?

- **API Documentation**: http://localhost:8000/docs
- **Project README**: See `README.md`
- **Phase 1 Details**: See `SETUP_PHASE1_COMPLETE.md`

---

## Pro Tips

1. **Use Groq for free, fast LLM access** during development
2. **Use Supabase** for free PostgreSQL database
3. **Enable DEBUG mode** in `.env` for detailed logs
4. **Use Docker** for easiest setup
5. **Check /docs** for interactive API testing

---

**Happy Building! 🚀**

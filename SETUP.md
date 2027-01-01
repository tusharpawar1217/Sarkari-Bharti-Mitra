# 🚀 BharatGov AI - Complete Setup Guide

**One-stop guide to get the system running locally**

---

## 📋 **Prerequisites**

```
✅ Python 3.10 or higher
✅ Node.js 18+ and npm/yarn
✅ Git
✅ 4GB RAM minimum (8GB recommended)
✅ Internet connection (for API calls)
```

---

## ⚡ **Quick Start (5 Minutes)**

### **1. Clone Repository**

```bash
git clone https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra.git
cd Sarkari-Bharti-Mitra
```

### **2. Backend Setup**

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env  # Windows
# OR
cp .env.example .env    # Linux/Mac

# Add your Groq API key to .env
# Get free key from: https://console.groq.com/
# Edit .env and add: GROQ_API_KEY=your_key_here
```

### **3. Run Database Migrations**

```bash
# Initialize database
alembic upgrade head

# Verify database created
ls data/  # Should see bharatgov_ai.db
```

### **4. Start Backend Server**

```bash
# Start FastAPI server
uvicorn app.main:app --reload --port 8000

# Server running at: http://localhost:8000
# API docs at: http://localhost:8000/docs
```

### **5. Frontend Setup (New Terminal)**

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install
# OR
yarn install

# Create .env file
copy .env.example .env.local  # Windows
# OR
cp .env.example .env.local    # Linux/Mac

# Start development server
npm run dev
# OR
yarn dev

# Frontend running at: http://localhost:3000
```

### **6. Open Browser**

```
🌐 Frontend: http://localhost:3000
📚 API Docs: http://localhost:8000/docs
🔧 Health Check: http://localhost:8000/health
```

---

## 🔑 **Environment Configuration**

### **Backend (.env)**

```bash
# Required - Get from https://console.groq.com/
GROQ_API_KEY=gsk_your_api_key_here

# Optional - Defaults work fine
DATABASE_URL=sqlite+aiosqlite:///./data/bharatgov_ai.db
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### **Frontend (.env.local)**

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=Bharat Sarthi Mitr
```

---

## 📦 **Dependencies Breakdown**

### **Backend (Python)**

```bash
# Core
fastapi==0.104.1          # API framework
uvicorn==0.24.0           # ASGI server
pydantic==2.5.0           # Data validation

# Database
sqlalchemy==2.0.23        # ORM
alembic==1.13.0           # Migrations
aiosqlite==0.19.0         # Async SQLite

# LLM & RAG
langchain==0.1.0          # LLM orchestration
langchain-groq==0.0.1     # Groq integration
chromadb==0.4.18          # Vector database
sentence-transformers==2.2.2  # Embeddings

# Document Processing
pypdf2==3.0.1             # PDF extraction
pdfplumber==0.10.3        # Advanced PDF parsing
pytesseract==0.3.10       # OCR for scanned PDFs
Pillow==10.1.0            # Image processing

# NLP
spacy==3.7.2              # NLP processing
transformers==4.35.2      # HuggingFace models

# Utilities
python-dotenv==1.0.0      # Environment variables
requests==2.31.0          # HTTP requests
beautifulsoup4==4.12.2    # Web scraping
python-multipart==0.0.6   # File uploads
```

### **Frontend (Node.js)**

```bash
# Framework
next==14.0.3              # React framework
react==18.2.0             # UI library
typescript==5.3.2         # Type safety

# UI Components
@mui/material==5.14.18    # Material UI
tailwindcss==3.3.5        # Utility CSS

# State & API
axios==1.6.2              # HTTP client
react-query==3.39.3       # Data fetching
zustand==4.4.6            # State management

# Utilities
react-markdown==9.0.1     # Markdown rendering
react-toastify==9.1.3     # Notifications
date-fns==2.30.0          # Date formatting
```

---

## 🗄️ **Database Setup**

### **SQLite (Default - No setup needed)**

```bash
# Database auto-created at
backend/data/bharatgov_ai.db

# View database
sqlite3 backend/data/bharatgov_ai.db
.tables
.schema users
.quit
```

### **PostgreSQL (Optional - Production)**

```bash
# Install PostgreSQL
# Windows: Download from postgresql.org
# Linux: sudo apt-get install postgresql
# Mac: brew install postgresql

# Create database
createdb bharatgov_ai

# Update .env
DATABASE_URL=postgresql+asyncpg://username:password@localhost/bharatgov_ai

# Run migrations
alembic upgrade head
```

---

## 🧪 **Testing the Setup**

### **1. Test Backend API**

```bash
# Health check
curl http://localhost:8000/health

# Should return:
{
  "status": "healthy",
  "version": "1.0.0",
  "database": "connected"
}

# Test chat endpoint
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is SSC CGL?"}'
```

### **2. Test Frontend**

```bash
# Open browser
http://localhost:3000

# Try features:
✅ Ask a question in chat
✅ Upload a PDF (if implemented)
✅ View job notifications
✅ Check eligibility
```

### **3. Run Evaluation Tests**

```bash
cd backend
python tests/run_rag_evaluation_standalone.py

# Should show:
📊 Evaluating 100 test queries...
✅ Recall@3: 69%
✅ MRR: 100%
✅ Citation: 89%
```

---

## 🔧 **Common Issues & Fixes**

### **Issue 1: Groq API Key Error**

```
Error: "Invalid API key" or "Authentication failed"

Fix:
1. Get free key from https://console.groq.com/
2. Copy API key
3. Open backend/.env
4. Set: GROQ_API_KEY=your_key_here
5. Restart backend server
```

### **Issue 2: Port Already in Use**

```
Error: "Address already in use" or "Port 8000 is busy"

Fix:
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9

# Or use different port
uvicorn app.main:app --port 8001
```

### **Issue 3: Module Not Found**

```
Error: "ModuleNotFoundError: No module named 'langchain'"

Fix:
# Make sure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Reinstall dependencies
pip install -r requirements.txt
```

### **Issue 4: Database Migration Error**

```
Error: "Target database is not up to date"

Fix:
# Reset database
rm backend/data/bharatgov_ai.db

# Re-run migrations
alembic upgrade head
```

### **Issue 5: Sentence Transformers Error**

```
Error: "Could not load libtorchcodec"

Fix:
# This is a known PyTorch issue, system still works
# To fix (optional):
pip uninstall torchcodec
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

### **Issue 6: Frontend API Connection Error**

```
Error: "Network Error" or "CORS policy"

Fix:
1. Check backend is running: http://localhost:8000/health
2. Check CORS settings in backend/.env:
   CORS_ORIGINS=http://localhost:3000
3. Check frontend .env.local:
   NEXT_PUBLIC_API_URL=http://localhost:8000
4. Restart both servers
```

---

## 📁 **Project Structure**

```
bharatgov-ai/
├── backend/
│   ├── app/
│   │   ├── api/routes/         # API endpoints
│   │   ├── core/
│   │   │   ├── agents/         # LangGraph agents
│   │   │   ├── chunking/       # Embeddings & vector store
│   │   │   ├── discovery/      # Web scraping
│   │   │   └── document_processor/  # PDF processing
│   │   ├── models/             # Database models
│   │   └── main.py             # FastAPI app
│   ├── alembic/                # DB migrations
│   ├── data/                   # SQLite DB & uploads
│   ├── tests/                  # Test suite
│   ├── requirements.txt        # Python dependencies
│   └── .env                    # Environment variables
│
├── frontend/
│   ├── src/
│   │   ├── app/                # Next.js 13+ app router
│   │   ├── components/         # React components
│   │   ├── lib/                # Utilities
│   │   └── styles/             # CSS/Tailwind
│   ├── public/                 # Static assets
│   ├── package.json            # Node dependencies
│   └── .env.local              # Frontend env vars
│
├── docs/                       # Documentation
├── .github/workflows/          # CI/CD
├── README.md                   # Project overview
└── SETUP.md                    # This file
```

---

## 🚀 **Development Workflow**

### **Daily Development**

```bash
# Terminal 1: Backend
cd backend
venv\Scripts\activate  # Activate venv
uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev

# Terminal 3: Testing/Commands
cd backend
python tests/run_rag_evaluation_standalone.py
```

### **Adding New Features**

```bash
# 1. Create new API endpoint
backend/app/api/routes/my_feature.py

# 2. Add route to main.py
app.include_router(my_feature.router)

# 3. Create frontend component
frontend/src/components/MyFeature.tsx

# 4. Test locally
# 5. Write tests
# 6. Commit & push
```

### **Database Changes**

```bash
# 1. Update models in backend/app/models/
# 2. Create migration
alembic revision --autogenerate -m "description"

# 3. Review migration in alembic/versions/
# 4. Apply migration
alembic upgrade head

# 5. Test changes
```

---

## 📊 **Monitoring & Logs**

### **Backend Logs**

```bash
# View logs
tail -f backend/logs/app.log

# Check specific errors
grep ERROR backend/logs/app.log
```

### **API Monitoring**

```bash
# FastAPI built-in docs
http://localhost:8000/docs

# Health endpoint
http://localhost:8000/health

# Metrics (if implemented)
http://localhost:8000/metrics
```

---

## 🎯 **Production Deployment**

### **Environment Setup**

```bash
# 1. Update .env for production
DEBUG=false
DATABASE_URL=postgresql://...
CORS_ORIGINS=https://yourdomain.com

# 2. Build frontend
cd frontend
npm run build

# 3. Use production server
cd backend
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### **Docker Deployment (Optional)**

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps
```

---

## 🆘 **Getting Help**

### **Resources**

- **API Documentation**: http://localhost:8000/docs
- **GitHub Issues**: https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/issues
- **Email**: tusharpawar1217@gmail.com

### **Debug Mode**

```bash
# Enable detailed logging
# In backend/.env
DEBUG=true
LOG_LEVEL=DEBUG

# Restart server
uvicorn app.main:app --reload --log-level debug
```

---

## ✅ **Setup Checklist**

```
Before starting development:
□ Python 3.10+ installed
□ Node.js 18+ installed
□ Git configured
□ Groq API key obtained
□ Virtual environment created
□ Dependencies installed
□ Database initialized
□ Environment variables set
□ Backend running (port 8000)
□ Frontend running (port 3000)
□ Health check passes
□ Test query works
□ Evaluation tests pass
```

---

## 🎓 **Next Steps**

After setup is complete:

1. **Explore API Docs**: http://localhost:8000/docs
2. **Try Chat Interface**: http://localhost:3000
3. **Upload Sample PDF**: Test document processing
4. **Run Evaluation**: `python tests/run_rag_evaluation_standalone.py`
5. **Check Metrics**: Review evaluation results
6. **Customize**: Modify prompts, add features
7. **Deploy**: Follow production deployment guide

---

## 📝 **Notes**

- **Development**: SQLite is fine, fast, no setup needed
- **Production**: Use PostgreSQL for better performance
- **API Key**: Groq is free tier, 30 requests/minute
- **Embeddings**: Downloaded automatically on first run (~420MB)
- **PDFs**: Store in `backend/data/uploads/`
- **Vector DB**: ChromaDB data in `backend/data/vector_db/`

---

**Setup complete! You're ready to develop! 🚀**

For project overview, see [README.md](README.md)

For detailed documentation, see [docs/](docs/)

# 🚀 Starting BharatGov AI Server

## Quick Start (Without Database)

The server can run without PostgreSQL for initial testing:

```powershell
cd bharatgov-ai\backend
python -m uvicorn app.main:app --reload --port 8000
```

Then visit:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## Full Setup (With Database)

### Option 1: Using Docker (Recommended)

```powershell
# From project root
cd bharatgov-ai
docker-compose up -d postgres redis
```

Wait 10 seconds for PostgreSQL to start, then:

```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

### Option 2: Using Supabase (Free Cloud Database)

1. Go to https://supabase.com and create a free account
2. Create a new project
3. Copy your connection details
4. Update `.env`:

```env
DATABASE_URL=postgresql://postgres:[your-password]@[your-host]:5432/postgres
SUPABASE_URL=https://[your-project].supabase.co
SUPABASE_ANON_KEY=[your-anon-key]
```

5. Start the server:

```powershell
cd bharatgov-ai\backend
python -m uvicorn app.main:app --reload --port 8000
```

---

## Testing the API

### 1. Health Check

```powershell
curl http://localhost:8000/health
```

Or visit http://localhost:8000/health in your browser.

### 2. Upload a PDF (Using Swagger UI)

1. Go to http://localhost:8000/docs
2. Find `POST /api/v1/ingestion/upload`
3. Click "Try it out"
4. Upload a recruitment PDF
5. Click "Execute"

### 3. Upload a PDF (Using PowerShell)

```powershell
$pdfPath = "path\to\your\recruitment_notice.pdf"
curl -X POST "http://localhost:8000/api/v1/ingestion/upload" `
  -F "file=@$pdfPath" `
  -F "perform_ocr=true"
```

---

## Troubleshooting

### "Module not found" errors

```powershell
# Make sure virtual environment is activated
cd bharatgov-ai\backend
.\venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### "Database connection failed"

If you don't have PostgreSQL running, the health check will show "degraded" status, but the API will still work for PDF processing. Database is only needed for storing documents.

**Workaround**: Use in-memory mode (temporarily comment out database operations in routes).

### Port 8000 already in use

```powershell
# Use a different port
python -m uvicorn app.main:app --reload --port 8001
```

Then visit http://localhost:8001/docs

---

## What Works Now

✅ **PDF Upload & Processing**
- Upload PDF files via API
- Text extraction (PyMuPDF)
- OCR for scanned pages (Tesseract with Marathi/Hindi/English)
- Table extraction (pdfplumber)
- Language detection

✅ **API Endpoints**
- `GET /health` - Check server status
- `POST /api/v1/ingestion/upload` - Upload and process PDF
- `GET /api/v1/ingestion/document/{id}` - Get document info
- `DELETE /api/v1/ingestion/document/{id}` - Delete document

⏳ **Coming Next** (Phase 1 remaining)
- Text cleaning and preprocessing
- NER and structured extraction
- Q&A chat (Phase 2)
- Eligibility checking (Phase 3)

---

## Next Steps

1. **Test PDF Upload**: Use the Swagger UI to upload a sample recruitment PDF
2. **Review Results**: Check the extracted text, tables, and metadata
3. **Continue Building**: Move to Task #4 (Text Cleaning) or Task #5 (Structured Extraction)

---

**Need Help?**

- Check logs in `backend/logs/app.log`
- Use Swagger UI at http://localhost:8000/docs for interactive testing
- See `QUICKSTART.md` for detailed setup instructions

# BharatGov AI - Architecture Guide

**Version:** 1.0.0  
**Last Updated:** December 9, 2026

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Component Details](#component-details)
4. [Data Flow](#data-flow)
5. [Technology Stack](#technology-stack)
6. [Design Decisions](#design-decisions)
7. [Scalability](#scalability)
8. [Security Architecture](#security-architecture)

---

## System Overview

BharatGov AI is a **multilingual recruitment intelligence platform** built on a modern microservices-inspired architecture with:

- **Frontend:** React SPA for user interactions
- **Backend:** FastAPI REST API for business logic
- **Database:** PostgreSQL for persistent storage
- **Vector DB:** FAISS for semantic search
- **LLM Integration:** Groq/OpenAI/Anthropic for AI capabilities
- **OCR:** Tesseract for multilingual text extraction

**Key Features:**
- 📄 PDF extraction & OCR (English/Hindi/Marathi)
- 🤖 LLM-based structured extraction
- 🔍 RAG retrieval with citations
- ✅ Automated eligibility checking (97%+ accuracy)
- 📊 Multi-format reports (PDF/HTML/JSON/Calendar)
- 🌐 Multilingual support

---

## Architecture Diagram

###  High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER LAYER                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐     │
│  │   Browser    │    │    Mobile    │    │   Desktop    │     │
│  │  (Chrome)    │    │   (Safari)   │    │  (Electron)  │     │
│  └──────────────┘    └──────────────┘    └──────────────┘     │
│           │                  │                    │              │
└───────────┼──────────────────┼────────────────────┼─────────────┘
            │                  │                    │
            └──────────────────┴────────────────────┘
                               │
                        HTTPS (TLS 1.3)
                               │
┌──────────────────────────────▼─────────────────────────────────┐
│                      LOAD BALANCER                              │
│                   (Nginx / Cloudflare)                          │
└─────────────────────────────────────────────────────────────────┘
            │                                       │
            │                                       │
    ┌───────▼────────┐                     ┌───────▼────────┐
    │                 │                     │                 │
    │   FRONTEND      │                     │    BACKEND      │
    │   (React SPA)   │◀───────REST────────▶│  (FastAPI)      │
    │                 │       API           │                 │
    │  - Vite Build   │                     │  - Uvicorn      │
    │  - Tailwind CSS │                     │  - Async I/O    │
    │  - i18next      │                     │  - Pydantic     │
    │                 │                     │                 │
    │  Port: 3000     │                     │  Port: 8000     │
    └─────────────────┘                     └────────┬────────┘
                                                     │
                                    ┌────────────────┼────────────────┐
                                    │                │                │
                            ┌───────▼──────┐  ┌──────▼──────┐  ┌───▼────┐
                            │              │  │             │  │        │
                            │ PostgreSQL   │  │   FAISS     │  │  LLMs  │
                            │  Database    │  │  Vector DB  │  │        │
                            │              │  │             │  │ Groq/  │
                            │ - Documents  │  │ - Embeddings│  │ OpenAI │
                            │ - Extractions│  │ - Chunks    │  │        │
                            │ - Users      │  │ - Search    │  │        │
                            │              │  │             │  │        │
                            │ Port: 5432   │  │  In-Memory  │  │  API   │
                            └──────────────┘  └─────────────┘  └────────┘
```

### Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        BACKEND LAYERS                            │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      API LAYER (Routes)                          │
├─────────────────────────────────────────────────────────────────┤
│  /health  /ingestion  /extraction  /chat  /eligibility          │
└─────────────────────────────────────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                     BUSINESS LOGIC LAYER                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Document    │  │  Extraction  │  │  Eligibility │          │
│  │  Processor   │  │  Engine      │  │  Checker     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  RAG         │  │  LangGraph   │  │  Report      │          │
│  │  Pipeline    │  │  Agent       │  │  Generator   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                      DATA ACCESS LAYER                           │
├─────────────────────────────────────────────────────────────────┤
│  ORM (SQLAlchemy)  │  Vector Store  │  File System              │
└─────────────────────────────────────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                      INFRASTRUCTURE LAYER                        │
├─────────────────────────────────────────────────────────────────┤
│  PostgreSQL  │  FAISS  │  File Storage  │  External APIs        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Details

### Frontend (React + TypeScript)

**Purpose:** User interface for job seekers

**Key Technologies:**
- **React 18:** UI framework
- **TypeScript:** Type safety
- **Vite:** Build tool (fast HMR)
- **Tailwind CSS:** Styling
- **i18next:** Localization (en/hi/mr)
- **Axios:** HTTP client
- **React Router:** Navigation

**Components:**
```
src/
├── components/
│   ├── FileUpload.tsx       # PDF upload with drag & drop
│   ├── ExtractionView.tsx   # Display extracted data
│   ├── ChatInterface.tsx    # Q&A interface
│   ├── EligibilityForm.tsx  # Eligibility checking form
│   └── ReportViewer.tsx     # Report display
├── services/
│   └── api.ts               # API client
├── i18n/
│   └── locales/             # Translations
│       ├── en.json
│       ├── hi.json
│       └── mr.json
└── App.tsx
```

**State Management:** React Context API + Hooks

---

### Backend (FastAPI)

**Purpose:** Business logic and API endpoints

**Key Technologies:**
- **FastAPI:** Modern Python web framework
- **Uvicorn:** ASGI server
- **Pydantic:** Data validation
- **SQLAlchemy:** ORM
- **asyncpg:** Async PostgreSQL
- **LangChain:** LLM orchestration
- **LangGraph:** Agent workflow

**Structure:**
```
backend/app/
├── api/
│   └── routes/              # REST endpoints
│       ├── health.py
│       ├── ingestion.py
│       ├── extraction.py
│       ├── chat.py
│       └── eligibility.py
├── core/
│   ├── document_processor/  # PDF + OCR
│   ├── chunking/            # Semantic chunking
│   ├── extraction/          # LLM extraction
│   ├── eligibility/         # Eligibility engine
│   ├── discovery/           # Job discovery
│   ├── reports/             # Report generation
│   └── database.py          # Database connection
├── models/
│   └── schemas.py           # Pydantic models
├── utils/
│   ├── logging.py
│   └── prompts.py           # LLM prompts
├── config.py                # Configuration
└── main.py                  # FastAPI app
```

---

### Database (PostgreSQL)

**Purpose:** Persistent storage

**Schema:**

```sql
-- Documents table
documents (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(255),
    file_path VARCHAR(500),
    upload_date TIMESTAMP DEFAULT NOW(),
    page_count INTEGER,
    detected_language VARCHAR(10),
    processing_status VARCHAR(50),
    metadata JSONB
)

-- Extractions table
extractions (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
    organization VARCHAR(255),
    posts TEXT[],
    vacancies JSONB,
    qualification JSONB,
    age_limit JSONB,
    fees JSONB,
    dates JSONB,
    selection_process TEXT[],
    confidence_score FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
)

-- Document chunks (for RAG)
document_chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
    chunk_text TEXT,
    chunk_index INTEGER,
    section_type VARCHAR(50),
    embedding VECTOR(384),
    metadata JSONB
)

-- Query history
queries (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id),
    query_text TEXT,
    answer_text TEXT,
    citations JSONB,
    confidence FLOAT,
    language VARCHAR(10),
    created_at TIMESTAMP DEFAULT NOW()
)

-- Eligibility checks
eligibility_checks (
    id SERIAL PRIMARY KEY,
    candidate_name VARCHAR(255),
    candidate_data JSONB,
    job_data JSONB,
    result JSONB,
    created_at TIMESTAMP DEFAULT NOW()
)

-- Feedback
feedback (
    id SERIAL PRIMARY KEY,
    related_id INTEGER,
    feedback_type VARCHAR(50),
    rating INTEGER,
    comment TEXT,
    created_at TIMESTAMP DEFAULT NOW()
)
```

**Indexes:**
```sql
CREATE INDEX idx_documents_upload_date ON documents(upload_date);
CREATE INDEX idx_extractions_document_id ON extractions(document_id);
CREATE INDEX idx_chunks_document_id ON document_chunks(document_id);
CREATE INDEX idx_queries_document_id ON queries(document_id);
CREATE INDEX idx_queries_created_at ON queries(created_at);
```

---

### Vector Database (FAISS)

**Purpose:** Semantic similarity search for RAG

**Configuration:**
```python
# In-memory FAISS index
index = faiss.IndexFlatL2(384)  # 384-dimensional embeddings

# With metadata storage
doc_store = {
    chunk_id: {
        "text": chunk_text,
        "document_id": doc_id,
        "section": section_type,
        "page": page_num
    }
}
```

**Embedding Model:**
```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-mpnet-base-v2')
# Supports: English, Hindi, Marathi, 50+ languages
# Dimension: 768 (reduced to 384 for efficiency)
```

---

## Data Flow

### 1. Document Upload & Processing Flow

```
User
  │
  │ 1. Upload PDF
  ▼
Frontend (React)
  │
  │ 2. Send multipart/form-data
  ▼
Backend API (/ingestion/upload)
  │
  │ 3. Save file
  ▼
Document Processor
  │
  ├─► PDF Extractor (PyMuPDF)
  │   │
  │   ├─► Extract text from each page
  │   └─► Detect tables (pdfplumber)
  │
  ├─► OCR Handler (Tesseract)
  │   │
  │   └─► If text extraction fails or low quality
  │       └─► OCR with eng+hin+mar languages
  │
  ├─► Language Detector
  │   │
  │   └─► Detect primary language
  │
  ├─► Text Cleaner
  │   │
  │   ├─► Unicode normalization
  │   ├─► Remove noise
  │   └─► Clean Devanagari text
  │
  └─► Section Parser
      │
      └─► Classify sections:
          - Eligibility
          - Qualification
          - Age limits
          - Fees
          - Dates
          - Selection process
          - Vacancy details
  │
  │ 4. Store document
  ▼
PostgreSQL (documents table)
  │
  │ 5. Return document_id
  ▼
Frontend
  │
  └─► Display success + document details
```

### 2. Data Extraction Flow

```
User
  │
  │ 1. Click "Extract Data"
  ▼
Frontend
  │
  │ 2. POST /extraction/extract/{document_id}
  ▼
Backend API
  │
  │ 3. Retrieve document
  ▼
PostgreSQL
  │
  ▼
Extraction Engine
  │
  ├─► Prepare prompt with document text
  │
  ├─► Send to LLM (Groq/OpenAI)
  │   │
  │   └─► Structured extraction with JSON schema
  │
  ├─► Parse LLM response
  │
  ├─► Validate with Pydantic models
  │
  └─► Retry if validation fails (max 3 attempts)
  │
  │ 4. Store extraction
  ▼
PostgreSQL (extractions table)
  │
  │ 5. Return structured data
  ▼
Frontend
  │
  └─► Display extracted information in cards
```

### 3. RAG Q&A Flow

```
User
  │
  │ 1. Ask question
  ▼
Frontend
  │
  │ 2. POST /chat/ask
  ▼
Backend API
  │
  ▼
LangGraph Agent
  │
  ├─► STEP 1: Understand Query
  │   │
  │   └─► Analyze intent
  │
  ├─► STEP 2: Plan Retrieval
  │   │
  │   └─► Identify keywords
  │
  ├─► STEP 3: Retrieve Context
  │   │
  │   ├─► Generate query embedding
  │   │
  │   ├─► Search FAISS (dense retrieval)
  │   │   │
  │   │   └─► Top 10 similar chunks
  │   │
  │   ├─► Search BM25 (sparse retrieval)
  │   │   │
  │   │   └─► Top 10 keyword matches
  │   │
  │   ├─► Merge results (alpha=0.5)
  │   │
  │   └─► Rerank with cross-encoder
  │       │
  │       └─► Top 3 most relevant
  │
  ├─► STEP 4: Generate Answer
  │   │
  │   ├─► Augment prompt with context
  │   │
  │   └─► Send to LLM
  │
  ├─► STEP 5: Verify Answer
  │   │
  │   ├─► Check groundedness
  │   │
  │   ├─► Extract citations
  │   │
  │   └─► Calculate confidence
  │
  └─► STEP 6: Return Response
      │
      └─► Answer + citations + confidence
  │
  │ 4. Store query
  ▼
PostgreSQL (queries table)
  │
  │ 5. Return answer
  ▼
Frontend
  │
  └─► Display answer with citations
```

### 4. Eligibility Checking Flow

```
User
  │
  │ 1. Fill profile + select job
  ▼
Frontend
  │
  │ 2. POST /eligibility/check
  ▼
Backend API
  │
  ▼
Eligibility Checker
  │
  ├─► Parse candidate profile
  │
  ├─► Parse job rules
  │
  ├─► Calculate age
  │   │
  │   └─► Apply relaxations (SC/ST/OBC/PwBD)
  │
  ├─► Check qualification
  │   │
  │   ├─► Level matching
  │   │
  │   └─► Field matching
  │
  ├─► Check experience
  │
  ├─► Check domicile
  │
  ├─► Calculate confidence
  │   │
  │   └─► Based on passed rules
  │
  └─► Generate recommendations
  │
  │ 3. Store result
  ▼
PostgreSQL (eligibility_checks table)
  │
  │ 4. Return eligibility result
  ▼
Frontend
  │
  └─► Display eligibility status + details
```

---

## Technology Stack

### Frontend Stack

| Technology | Version | Purpose |
|-----------|---------|---------|
| React | 18.2.0 | UI framework |
| TypeScript | 5.2.2 | Type safety |
| Vite | 5.0.8 | Build tool |
| Tailwind CSS | 3.4.0 | Styling |
| react-i18next | 14.0.0 | Localization |
| Axios | 1.6.2 | HTTP client |
| React Router | 6.20.0 | Routing |

### Backend Stack

| Technology | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10+ | Language |
| FastAPI | 0.104.0 | Web framework |
| Uvicorn | 0.24.0 | ASGI server |
| Pydantic | 2.5.0 | Validation |
| SQLAlchemy | 2.0.0 | ORM |
| asyncpg | 0.29.0 | Async PostgreSQL |
| LangChain | 0.1.0 | LLM orchestration |
| LangGraph | 0.0.10 | Agent workflow |
| sentence-transformers | 2.2.2 | Embeddings |
| FAISS | 1.7.4 | Vector search |

### Infrastructure Stack

| Technology | Version | Purpose |
|-----------|---------|---------|
| PostgreSQL | 15.0 | Database |
| Tesseract OCR | 5.3.0 | OCR engine |
| PyMuPDF | 1.23.0 | PDF parsing |
| Docker | 24.0.0 | Containerization |
| Nginx | 1.24.0 | Reverse proxy |

### External APIs

| Service | Purpose | Fallback |
|---------|---------|----------|
| Groq | LLM (primary) | OpenAI |
| OpenAI | LLM (fallback) | Anthropic |
| Anthropic | LLM (fallback 2) | - |

---

## Design Decisions

### 1. Why FastAPI?

**Chosen:** FastAPI  
**Alternatives:** Flask, Django REST Framework

**Reasons:**
- ✅ Async support (crucial for LLM API calls)
- ✅ Automatic OpenAPI documentation
- ✅ Pydantic validation (type safety)
- ✅ High performance (comparable to Node.js)
- ✅ Modern Python (3.10+)

### 2. Why React (not Next.js)?

**Chosen:** React + Vite  
**Alternatives:** Next.js, Vue, Svelte

**Reasons:**
- ✅ Client-side rendering sufficient
- ✅ Vite's fast HMR
- ✅ Flexible deployment (Vercel/Netlify/S3)
- ✅ No SSR complexity needed
- ✅ Separation of frontend/backend

### 3. Why FAISS (not Pinecone)?

**Chosen:** FAISS (In-Memory)  
**Alternatives:** Pinecone, Weaviate, Qdrant

**Reasons:**
- ✅ Free (no API costs)
- ✅ Fast (in-memory)
- ✅ No external dependency
- ✅ Sufficient for MVP
- ⚠️ Future: May migrate to Pinecone for scale

### 4. Why Groq (not only OpenAI)?

**Chosen:** Groq (primary)  
**Alternatives:** OpenAI, Anthropic, Local LLMs

**Reasons:**
- ✅ Free tier available
- ✅ Fast inference (<1s)
- ✅ Multilingual support
- ✅ Cost-effective
- ✅ OpenAI as fallback

### 5. Why PostgreSQL (not MongoDB)?

**Chosen:** PostgreSQL  
**Alternatives:** MongoDB, MySQL, Supabase

**Reasons:**
- ✅ ACID compliance
- ✅ JSON support (JSONB)
- ✅ Vector extension (pgvector) available
- ✅ Mature ecosystem
- ✅ Supabase compatibility

---

## Scalability

### Current Capacity

| Metric | Capacity |
|--------|----------|
| Concurrent Users | ~100 |
| Requests/Second | ~50 |
| PDF Processing | ~10/min |
| Database Size | ~10 GB |
| Vector Storage | ~1M chunks |

### Scaling Strategy

#### Horizontal Scaling

```
┌──────────────┐     ┌──────────────┐
│   Backend    │     │   Backend    │
│  Instance 1  │     │  Instance 2  │
└──────┬───────┘     └──────┬───────┘
       │                     │
       └──────────┬──────────┘
                  │
           ┌──────▼──────┐
           │Load Balancer│
           └─────────────┘
```

#### Database Scaling

```
┌──────────────┐
│   Primary    │
│  PostgreSQL  │
└──────┬───────┘
       │
       ├─► Read Replica 1
       ├─► Read Replica 2
       └─► Read Replica 3
```

#### Caching Layer

```
┌──────────────┐
│    Redis     │
│    Cache     │
└──────┬───────┘
       │
       ├─► Extraction results (1 hour TTL)
       ├─► Query answers (30 min TTL)
       └─► Eligibility results (15 min TTL)
```

---

## Security Architecture

### Authentication & Authorization

```
User Request
     │
     ▼
  API Key / JWT
     │
     ▼
  Validation
     │
     ├─► Valid ──► Allow
     └─► Invalid ──► 401 Unauthorized
```

### Data Security

**In Transit:**
- ✅ HTTPS (TLS 1.3)
- ✅ Certificate pinning (mobile)

**At Rest:**
- ✅ Database encryption
- ✅ File storage encryption
- ✅ API key hashing

**Input Validation:**
- ✅ Pydantic models
- ✅ File type validation
- ✅ Size limits
- ✅ SQL injection prevention (ORM)

**Rate Limiting:**
```python
@app.get("/endpoint")
@limiter.limit("100/minute")
async def endpoint():
    ...
```

---

**Version:** 1.0.0  
**Last Updated:** December 9, 2026  
**For Questions:** architecture@bharatgov-ai.com


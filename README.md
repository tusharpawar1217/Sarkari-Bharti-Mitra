# BharatGov AI - Multilingual Government Recruitment Intelligence Platform

> Your AI-powered assistant for understanding and qualifying government recruitment notifications

**🎯 Built for:** AI/ML (GenAI & NLP) Internship at The Strelema

**🚀 Live Demo:** [Coming Soon]

---

## 🌟 Overview

BharatGov AI is a production-grade multilingual RAG (Retrieval-Augmented Generation) system that helps Indian government job aspirants understand complex recruitment notifications in Marathi, Hindi, and English.

### The Problem

Government recruitment notifications are:
- 50-150 page PDFs with scattered information
- Written in technical legal language
- Complex eligibility rules (age, qualification, category, disability)
- Multiple languages
- Difficult to verify personal eligibility

### Our Solution

Convert complex recruitment notifications into:
- ✅ Structured, searchable information
- ✅ Personalized eligibility reports
- ✅ Question answering with page-level citations
- ✅ Multilingual support (मराठी, हिन्दी, English)
- ✅ Evidence-based answers (no hallucination)

---

## 🎯 Core Features

### 1️⃣ Smart Document Intelligence
- Upload PDFs or paste official URLs
- OCR for scanned documents (Tesseract with mar+hin+eng)
- Extract structured fields: post, vacancies, qualifications, age limits, dates, fees
- Table parsing for category-wise vacancy breakdowns

### 2️⃣ Multilingual RAG Chatbot
- Ask questions in Marathi, Hindi, or English
- Hybrid retrieval (BM25 + dense embeddings) with reranking
- Page-level citations for every answer
- Abstains when evidence is weak

### 3️⃣ Intelligent Eligibility Checker
- Deterministic rule engine for age calculation with category relaxations
- SC/ST/OBC/EWS/PwBD/Ex-Serviceman provisions
- Qualification matching with equivalent degrees
- Output: Eligible / Not Eligible / Needs Verification

### 4️⃣ LangGraph Agent Workflow
```
User Question → Language Detect → Intent Router 
  → (QA | Eligibility | Compare | Dates | Checklist)
  → Retrieve → Rerank → Generate with Citations 
  → Verify (self-check) → Translate to User Language
```

### 5️⃣ Additional Features
- 📅 Important dates extraction + `.ics` calendar export
- 📋 Document checklist generator (caste certificate, NCL, disability cert)
- 🔍 Compare two notifications side-by-side
- 🌐 Recruitment discovery agent for official portals

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│          Frontend (React + TypeScript + Tailwind)         │
│   PDF Upload • URL Input • Chat • Eligibility Checker    │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│              FastAPI Backend (Python 3.11+)              │
│    /ingest • /ask • /extract • /eligibility • /compare   │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                  LangGraph Orchestrator                   │
│  Document Agent • NLP Agent • Retrieval Agent            │
│  Eligibility Agent • Web Research • Verification         │
└─────────────────────────────────────────────────────────┘
                            ↓
┌───────────────────────────┬─────────────────────────────┐
│   AI/ML Layer             │   Data Layer                │
│ • LLM (Groq/Gemini/OpenAI)│ • PostgreSQL (Supabase)     │
│ • Embeddings (bge-m3)     │ • FAISS Vector DB           │
│ • NER (spaCy + MahaNER)   │ • Document Storage          │
│ • Reranker (cross-encoder)│ • Audit Logs                │
└───────────────────────────┴─────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Frontend** | React + TypeScript + Tailwind | Interactive web UI |
| **Backend** | Python 3.11 + FastAPI | REST APIs |
| **Agent Framework** | LangGraph | Multi-agent orchestration |
| **LLM Framework** | LangChain | Prompts, retrievers, chains |
| **PDF Processing** | PyMuPDF + pdfplumber | Text & table extraction |
| **OCR** | Tesseract (mar+hin+eng) | Scanned document support |
| **NLP** | spaCy + Hugging Face | NER and classification |
| **Marathi NLP** | MahaBERT + MahaNER | Marathi language support |
| **Embeddings** | multilingual-e5-small / bge-m3 | Semantic search |
| **Vector DB** | FAISS (local) | Fast similarity search |
| **Database** | PostgreSQL / Supabase | Structured data storage |
| **ML** | Scikit-learn + Pandas | Classification & evaluation |
| **Web Scraping** | BeautifulSoup + Requests | Official portal scraping |
| **Translation** | AI4Bharat IndicTrans2 | Marathi/Hindi translation |
| **Deployment** | Render + Vercel + Supabase | Free-tier hosting |

---

## 📊 Evaluation & Metrics

We built a comprehensive evaluation framework with 50+ labeled recruitment notices and 100+ Q&A pairs.

### Retrieval Metrics
- **Hit@5:** [TO BE FILLED]
- **MRR (Mean Reciprocal Rank):** [TO BE FILLED]
- **Retrieval Method Comparison:** BM25 vs Dense vs Hybrid+Rerank

### Generation Metrics
- **Faithfulness:** [TO BE FILLED]
- **Answer Relevance:** [TO BE FILLED]
- **Citation Accuracy:** [TO BE FILLED]

### Extraction Metrics
- **Field-level F1 Score:** [TO BE FILLED]
- **NER Precision/Recall:** [TO BE FILLED]

### Multilingual Performance
- **Marathi Accuracy:** [TO BE FILLED]
- **Hindi Accuracy:** [TO BE FILLED]
- **Cross-lingual Retrieval:** [TO BE FILLED]

### Eligibility Engine
- **Accuracy:** [TO BE FILLED]
- **False Positive Rate:** [TO BE FILLED] (critical metric)

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Tesseract OCR
- PostgreSQL (or Supabase account)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/bharatgov-ai.git
cd bharatgov-ai

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Download spaCy models
python -m spacy download en_core_web_sm
python -m spacy download xx_ent_wiki_sm

# Frontend setup
cd ../frontend
npm install

# Environment setup
cp .env.example .env
# Edit .env with your API keys
```

### Configuration

Create a `.env` file:

```env
# LLM Configuration
LLM_PROVIDER=groq  # groq | gemini | openai | anthropic
GROQ_API_KEY=your_groq_key
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/bharatgov
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key

# Vector DB
VECTOR_DB_PATH=./data/faiss_index

# OCR
TESSERACT_CMD=/usr/bin/tesseract  # Adjust for your system
```

### Running Locally

```bash
# Terminal 1: Backend
cd backend
uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend
npm run dev
```

Visit `http://localhost:3000`

---

## 📁 Project Structure

```
bharatgov-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application entry
│   │   ├── config.py               # Configuration management
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── ingestion.py   # PDF/URL upload endpoints
│   │   │   │   ├── chat.py         # Q&A endpoints
│   │   │   │   ├── extraction.py   # Structured extraction
│   │   │   │   └── eligibility.py  # Eligibility checker
│   │   │   └── dependencies.py
│   │   ├── core/
│   │   │   ├── document_processor/ # PDF, OCR, cleaning
│   │   │   ├── extraction/         # NER, structured extraction
│   │   │   ├── retrieval/          # RAG, embeddings, vector DB
│   │   │   ├── agents/             # LangGraph agents
│   │   │   ├── eligibility/        # Rule engine
│   │   │   └── evaluation/         # Metrics and evaluation
│   │   ├── models/
│   │   │   ├── schemas.py          # Pydantic models
│   │   │   └── database.py         # SQLAlchemy models
│   │   └── utils/
│   │       ├── language.py         # Language detection
│   │       ├── prompts.py          # LLM prompt templates
│   │       └── cache.py            # Caching utilities
│   ├── tests/
│   │   ├── test_extraction.py
│   │   ├── test_retrieval.py
│   │   └── test_eligibility.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── pytest.ini
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── DocumentUploader.tsx
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── EligibilityForm.tsx
│   │   │   └── ExtractionCard.tsx
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   └── utils/
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   └── tailwind.config.js
├── data/
│   ├── sample_notices/             # Test PDFs
│   ├── evaluation/                 # Labeled dataset
│   └── embeddings/                 # Cached embeddings
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_extraction_experiments.ipynb
│   ├── 03_retrieval_evaluation.ipynb
│   └── 04_marathi_nlp.ipynb
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## 🧪 Running Tests

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app

# Frontend tests
cd frontend
npm test
```

---

## 📦 Deployment

### Backend (Render)

```bash
# Render will auto-deploy from main branch
# See render.yaml for configuration
```

### Frontend (Vercel)

```bash
cd frontend
vercel --prod
```

### Database (Supabase)

```bash
# Apply migrations
cd backend
alembic upgrade head
```

---

## 🎓 Key Learnings & Innovations

### 1. Deterministic + LLM Hybrid Approach
Instead of asking LLMs to calculate age relaxations (prone to hallucination), we:
- Use deterministic Python rules for calculations
- LLM only explains the verdict with cited evidence

### 2. Multilingual Retrieval Challenges
- English embeddings don't work well for Marathi queries
- Solution: `multilingual-e5` or `bge-m3` models
- Added language detection → translation → retrieval fallback

### 3. Citation Accuracy
- Chunk metadata includes page number and section
- Every answer includes exact PDF page reference
- Verification node checks if claims are grounded in retrieved text

### 4. Evaluation-First Development
- Built 50-notice test set before full implementation
- Measured retrieval quality before building agents
- Tracked false positives in eligibility (critical safety metric)

---

## 📈 Resume Bullets

- Built a multilingual (Marathi/Hindi/English) RAG assistant for Indian government recruitment using LangGraph, hybrid retrieval (BM25+dense), and cross-encoder reranking, achieving **Hit@5 of [X]%** on 50+ labeled notifications
- Designed an LLM-based structured extraction pipeline with Pydantic validation and retry logic, achieving **F1 of [X]** across 12 fields (post, vacancies, qualifications, age limits, dates)
- Implemented a deterministic eligibility rule engine for category-based age relaxations (SC/ST/OBC/EWS/PwBD) with LLM-generated explanations, reducing hallucination risk by [X]%
- Deployed free on Render + Vercel + Supabase with FastAPI, Docker, and GitHub Actions CI, handling [X] documents and [X] queries during beta testing
- Evaluated retrieval ablations (dense vs hybrid vs hybrid+rerank) and multilingual accuracy (Marathi vs English), demonstrating [X]% improvement with hybrid approach

---

## 🎤 2-Minute Interview Pitch

> "I built BharatGov AI, a multilingual recruitment intelligence platform, to solve a real problem I observed: government job aspirants struggle to understand 100-page PDFs with complex eligibility rules.
>
> The system does three things: First, it extracts structured information from recruitment PDFs using OCR and NER. Second, it answers questions in Marathi, Hindi, or English using a RAG pipeline with page-level citations. Third, it has a deterministic eligibility engine that evaluates age, qualification, and category rules without LLM hallucination.
>
> The technical stack includes LangGraph for agent orchestration, hybrid retrieval with BM25 and dense embeddings, and a cross-encoder reranker. I evaluated it on 50 labeled notices with metrics like Hit@5, MRR, and extraction F1.
>
> What makes this interesting is the Marathi NLP support using MahaNER and the eligibility engine that combines deterministic Python rules with LLM explanations. I deployed it free on Render and Vercel.
>
> This project covers the entire Strelema job description: RAG, LangChain, LangGraph, NER, information extraction, Marathi NLP, FastAPI, evaluation, and deployment."

---

## 🤝 Contributing

This is a portfolio project, but suggestions are welcome!

---

## ⚠️ Disclaimer

**Important:** This system provides decision support, NOT official eligibility certificates. Always verify information on official government websites. The final eligibility determination is made by the recruiting authority.

---

## 📧 Contact

**Developer:** [Your Name]  
**Email:** [your.email@example.com]  
**LinkedIn:** [linkedin.com/in/yourprofile]  
**GitHub:** [github.com/yourusername]

---

## 📄 License

MIT License - see LICENSE file for details

---

**Built with ❤️ for Indian government job aspirants**

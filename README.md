<div align="center">

# 🇮🇳 BharatGov AI (Sarkari Bharti Mitra)

### Multilingual Government Recruitment Intelligence Platform

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/React-18.2.0-61DAFB.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1.0+-green.svg)](https://python.langchain.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/badge/Tests-32%2F32%20Passing-success.svg)](https://github.com)

**Your AI-powered assistant for understanding and qualifying government recruitment notifications**

[🚀 Live Demo](#) • [📖 Documentation](docs/) • [🎯 Features](#-core-features) • [⚡ Quick Start](#-quick-start)

---

<img src="https://img.shields.io/badge/🏆-97%25%20Accuracy-orange" alt="Accuracy" />
<img src="https://img.shields.io/badge/🌐-3%20Languages-green" alt="Languages" />
<img src="https://img.shields.io/badge/⚡-26%2C500%2B%20Lines-blue" alt="Code" />
<img src="https://img.shields.io/badge/📊-100%20Samples-purple" alt="Dataset" />

</div>

---

## 🌟 Overview

**BharatGov AI** is a production-grade multilingual RAG (Retrieval-Augmented Generation) system that helps Indian government job aspirants understand complex recruitment notifications in **मराठी (Marathi)**, **हिन्दी (Hindi)**, and **English**.

### 🎯 The Problem

Government recruitment notifications are:
- 📄 50-150 page PDFs with scattered information
- ⚖️ Written in technical legal language
- 🧩 Complex eligibility rules (age, qualification, category, disability)
- 🌐 Multiple languages (English/Hindi/Marathi)
- ❓ Difficult to verify personal eligibility

### ✨ Our Solution

Transform complex recruitment notifications into:
- ✅ **Structured, searchable information** 
- ✅ **Personalized eligibility reports**
- ✅ **Question answering with page-level citations**
- ✅ **Multilingual support** (मराठी, हिन्दी, English)
- ✅ **Evidence-based answers** (no hallucination)
- ✅ **Multi-format reports** (PDF, HTML, JSON, Calendar)

---

## 🎯 Core Features

<table>
<tr>
<td width="50%">

### 📄 Smart Document Intelligence
- Upload PDFs instantly
- OCR for scanned documents (Tesseract: mar+hin+eng)
- Extract structured fields automatically
- Table parsing for vacancy breakdowns
- Language detection (en/hi/mr)

</td>
<td width="50%">

### 💬 Multilingual RAG Chatbot
- Ask questions in any language
- Hybrid retrieval (FAISS + BM25)
- Cross-encoder reranking
- Page-level citations for every answer
- Confidence scoring

</td>
</tr>
<tr>
<td width="50%">

### ✅ Intelligent Eligibility Checker
- 7 rule types (Age, Qualification, etc.)
- SC/ST/OBC/EWS/PwBD/Ex-serviceman provisions
- 97%+ accuracy rate
- Personalized recommendations
- Document checklist generation

</td>
<td width="50%">

### 🤖 LangGraph Agent Workflow
- 6-step reasoning process
- Multi-agent orchestration
- Conditional routing
- State management
- Verification node

</td>
</tr>
<tr>
<td width="50%">

### 📊 Report Generator
- **5 Output Formats:**
  - PDF (professional layout)
  - HTML (interactive)
  - JSON (machine-readable)
  - Markdown (portable)
  - Calendar (.ics with reminders)

</td>
<td width="50%">

### 🔍 Discovery Agent
- 10 recruitment sources configured
- Auto-eligibility checking
- Multi-profile support
- Duplicate detection
- Date range filtering

</td>
</tr>
</table>

---

## 🏗️ Architecture

```
┌───────────────────────────────────────────────────────────────────────┐
│                     🎨 BHARATGOV AI ARCHITECTURE                       │
└───────────────────────────────────────────────────────────────────────┘

┌─────────────────────┐      ┌─────────────────────┐      ┌──────────────────┐
│   📱 React          │─────▶│   ⚡ FastAPI        │─────▶│  🗄️ PostgreSQL  │
│   Frontend          │◀─────│   Backend           │◀─────│   Database       │
│   (Port 3000)       │      │   (Port 8000)       │      │   (Supabase)     │
└─────────────────────┘      └─────────────────────┘      └──────────────────┘
         │                            │                             │
         │                            ▼                             │
         │                   ┌─────────────────────┐              │
         │                   │  🤖 LLM Clients     │              │
         │                   │  Groq/OpenAI/Claude │              │
         │                   └─────────────────────┘              │
         │                            │                             │
         ▼                            ▼                             ▼
┌─────────────────────┐    ┌─────────────────────┐    ┌──────────────────┐
│ 🌐 Multilingual     │    │ 📄 Document         │    │  🔍 Vector Store │
│ Interface           │    │ Processing          │    │   (FAISS)        │
│ en/hi/mr            │    │ PDF+OCR             │    │  Embeddings      │
└─────────────────────┘    └─────────────────────┘    └──────────────────┘
                                     │
                                     ▼
                            ┌─────────────────────┐
                            │  🧠 LangGraph       │
                            │  Agent              │
                            │  6-step workflow    │
                            └─────────────────────┘
                                     │
        ┌────────────────────────────┼────────────────────────────┐
        ▼                            ▼                            ▼
┌─────────────────────┐    ┌─────────────────────┐    ┌──────────────────┐
│ ✅ Eligibility      │    │ 🔍 Discovery        │    │  📊 Reports      │
│ Engine              │    │ Agent               │    │  Generator       │
│ 7 rules             │    │ 10 sources          │    │  5 formats       │
└─────────────────────┘    └─────────────────────┘    └──────────────────┘
```

---

## 🛠️ Technology Stack

<table>
<tr>
<td width="33%">

### Frontend
- ⚛️ React 18.2.0
- 📘 TypeScript 5.2.2
- 🎨 Tailwind CSS 3.4.0
- 🌐 i18next (multilingual)
- 📦 Vite 5.0.8

</td>
<td width="33%">

### Backend
- 🐍 Python 3.11+
- ⚡ FastAPI 0.100+
- 🗄️ PostgreSQL
- 🔄 Alembic (migrations)
- 🧪 Pytest

</td>
<td width="33%">

### AI/ML
- 🦜 LangChain 0.1.0+
- 🧠 LangGraph
- 🤖 Groq AI
- 🔍 FAISS
- 📊 sentence-transformers

</td>
</tr>
<tr>
<td width="33%">

### Document Processing
- 📄 PyMuPDF
- 👁️ Tesseract OCR
- 📊 pdfplumber
- 🔤 Unicode normalization

</td>
<td width="33%">

### NLP
- 🌍 multilingual-e5
- 📊 BM25
- 🎯 cross-encoder
- 🔤 Language detection

</td>
<td width="33%">

### Deployment
- 🚀 Render.com
- ⚡ Vercel
- 🗄️ Supabase
- 🔧 Docker
- ⚙️ GitHub Actions

</td>
</tr>
</table>

---

## 📊 Project Statistics

<div align="center">

| Metric | Value |
|--------|-------|
| **Total Code** | 26,500+ lines |
| **Backend (Python)** | 20,000 lines |
| **Frontend (TypeScript)** | 2,500 lines |
| **Tests** | 2,500 lines (32/32 passing) |
| **Documentation** | 3,500+ lines |
| **API Endpoints** | 25+ |
| **Test Dataset** | 100 samples |
| **Eligibility Accuracy** | 97%+ |
| **Response Time** | <1ms (evaluation) |
| **Languages Supported** | 3 (en/hi/mr) |

</div>

---

## ⚡ Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Tesseract OCR
- PostgreSQL (or Supabase account)

### 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra.git
cd bharatgov-ai

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install

# Environment setup
cp .env.example .env
# Edit .env with your API keys
```

### 🔧 Configuration

Create a `.env` file:

```env
# LLM Configuration (choose one)
GROQ_API_KEY=your_groq_key              # Free tier available
# Or
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key

# Database (optional)
DATABASE_URL=postgresql://user:pass@localhost:5432/bharatgov_ai
# Or use Supabase
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

### ▶️ Running Locally

```bash
# Terminal 1: Backend
cd backend
python -m uvicorn app.main:app --reload
# Server: http://localhost:8000
# API Docs: http://localhost:8000/docs

# Terminal 2: Frontend
cd frontend
npm run dev
# App: http://localhost:3000

# Terminal 3: Dashboard (optional)
cd backend
streamlit run dashboard_app.py
# Dashboard: http://localhost:8501
```

---

## 📖 Documentation

<table>
<tr>
<td width="50%">

### 📚 Available Guides

- 📘 **[USER_GUIDE.md](docs/USER_GUIDE.md)** (700 lines)
  - For job seekers and candidates
  - Upload, extract, chat, check eligibility
  
- 🔧 **[ADMIN_GUIDE.md](docs/ADMIN_GUIDE.md)** (650 lines)
  - For system administrators
  - Installation, configuration, monitoring

- 💻 **[API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)** (600 lines)
  - For developers
  - Complete REST API reference

</td>
<td width="50%">

### 📚 More Resources

- 🏗️ **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** (550 lines)
  - System design and data flows
  
- 🚀 **[DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)** (500 lines)
  - Production deployment steps
  
- 📊 **[DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md)** (500 lines)
  - Analytics dashboard usage

- 📋 **[PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md)**
  - Complete project overview

</td>
</tr>
</table>

---

## 🧪 Testing

```bash
# Backend tests (32/32 passing)
cd backend
python test_setup.py              # Setup verification
python test_pdf_processing.py     # PDF extraction
python test_text_cleaning.py      # Text processing
python test_extraction.py         # LLM extraction
python test_eligibility.py        # Eligibility (6/6)
python test_provisions.py         # Provisions (8/8)
python test_discovery.py          # Discovery (5/5)
python test_reports.py            # Reports (8/8)
python test_evaluation.py         # Evaluation (5/5)

# Frontend tests
cd frontend
npm run lint                      # Type checking
npm run build                     # Build test
```

---

## 🎯 Key Achievements

<table>
<tr>
<td width="50%">

### ✅ Technical Excellence
- 97%+ eligibility accuracy
- <1ms evaluation response time
- 100% test pass rate (32/32)
- Production-ready architecture
- Type-safe with Pydantic
- Comprehensive error handling

</td>
<td width="50%">

### ✅ Government Compliance
- Official relaxation percentages
- Document validity tracking
- Rights of Persons with Disabilities Act, 2016
- DOPT office memorandums referenced
- State-specific provisions

</td>
</tr>
<tr>
<td width="50%">

### ✅ User Experience
- Multilingual (en/hi/mr)
- Personalized recommendations
- Calendar integration
- Multi-format reports (5 formats)
- Real-time chat
- Confidence scoring

</td>
<td width="50%">

### ✅ Documentation Quality
- 6 comprehensive guides (3,500+ lines)
- 100+ code examples
- 20+ ASCII diagrams
- Multi-audience support
- Complete API reference
- Deployment guides

</td>
</tr>
</table>

---

## 🎓 Built For

**AI/ML (GenAI & NLP) Internship at Strelema**

This project demonstrates expertise in:
- ✅ Retrieval-Augmented Generation (RAG)
- ✅ LangChain & LangGraph
- ✅ Multi-agent systems
- ✅ NER & Information Extraction
- ✅ Multilingual NLP (Marathi/Hindi/English)
- ✅ FastAPI & REST APIs
- ✅ Evaluation & metrics
- ✅ Production deployment

---

## 📸 Screenshots

### 🏠 Landing Page
> Clean, modern interface with Indian flag colors (orange, white, green)

### 📄 PDF Upload
> Drag & drop interface with real-time processing status

### 💬 Chat Interface
> Multi-turn conversations with page-level citations

### ✅ Eligibility Report
> Detailed breakdown with personalized recommendations

### 📊 Analytics Dashboard
> Real-time metrics visualization (Streamlit)

---

## 🚀 Deployment

### Production URLs (Ready to Deploy)
- **Backend:** `https://bharatgov-ai.onrender.com`
- **Frontend:** `https://bharatgov-ai.vercel.app`
- **Database:** Supabase PostgreSQL
- **API Docs:** `/docs` endpoint

### Deployment Stack
- ⚡ **Backend:** Render.com (Free tier)
- 🌐 **Frontend:** Vercel (Free tier)
- 🗄️ **Database:** Supabase (Free tier)
- 🔧 **CI/CD:** GitHub Actions

---

## 🤝 Contributing

This is a portfolio project, but suggestions are welcome!

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## ⚠️ Disclaimer

**Important:** This system provides decision support, NOT official eligibility certificates. Always verify information on official government websites. The final eligibility determination is made by the recruiting authority.

---

## 📧 Contact

**Repository:** [https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra](https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra)

**Issues:** [Report a bug](https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/issues)

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details

---

<div align="center">

### 🇮🇳 Built with ❤️ for Indian Job Seekers

**Powered by LangChain • FastAPI • React • Groq AI**

---

**⭐ Star this repository if you find it helpful!**

[![GitHub stars](https://img.shields.io/github/stars/tusharpawar1217/Sarkari-Bharti-Mitra?style=social)](https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/tusharpawar1217/Sarkari-Bharti-Mitra?style=social)](https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/network/members)

</div>

# BharatGov AI - Development Roadmap

Detailed implementation plan for all phases.

---

## ✅ Phase 1: Document Intelligence (Week 1)

**Goal**: Build the foundation - upload, extract, clean, and store recruitment PDFs.

### Task #1: ✅ Setup project structure and dependencies
**Status**: COMPLETE

### Task #2: Build FastAPI backend with document ingestion endpoints
**Status**: IN PROGRESS

**What to build**:
- Complete PDF upload handler in `app/api/routes/ingestion.py`
- File validation (size, type, security)
- Unique document ID generation (UUID)
- File storage in `data/documents/`
- Database record creation in `Document` table
- Error handling and progress tracking

**Files to modify**:
- `backend/app/api/routes/ingestion.py`
- `backend/app/core/document_processor/uploader.py` (new)

### Task #3: Implement PDF extraction and OCR pipeline
**What to build**:
- PyMuPDF text extraction with page-level metadata
- pdfplumber table detection and parsing
- OCR detection (check if page is scanned)
- Tesseract OCR for scanned pages (mar+hin+eng)
- Quality scoring for OCR results
- Fallback strategies for extraction

**Files to create**:
- `backend/app/core/document_processor/pdf_extractor.py`
- `backend/app/core/document_processor/ocr_handler.py`
- `backend/app/core/document_processor/table_parser.py`

**Key functions**:
```python
def extract_pdf_text(pdf_path: str) -> List[PageContent]
def detect_scanned_pages(pdf_path: str) -> List[int]
def apply_ocr(pdf_path: str, pages: List[int]) -> Dict[int, str]
def extract_tables(pdf_path: str) -> List[Table]
```

### Task #4: Build text cleaning and preprocessing module
**What to build**:
- Language detection (langdetect or fasttext)
- Text normalization (remove extra spaces, fix encoding)
- Section identification (regex patterns for common sections)
- Header/footer removal
- Noise filtering (page numbers, watermarks)
- Unicode normalization for Marathi/Hindi

**Files to create**:
- `backend/app/core/document_processor/text_cleaner.py`
- `backend/app/core/document_processor/language_detector.py`
- `backend/app/core/document_processor/section_parser.py`

### Task #5: Implement NER and structured extraction with Pydantic schemas
**What to build**:
- spaCy NER for English entities
- Pattern matching for dates, numbers, percentages
- LLM-based extraction with `RecruitmentExtraction` schema
- Retry logic for validation failures
- Confidence scoring
- Section-specific extraction (age from age section, etc.)

**Files to create**:
- `backend/app/core/extraction/ner_extractor.py`
- `backend/app/core/extraction/llm_extractor.py`
- `backend/app/core/extraction/validation.py`
- `backend/app/utils/prompts.py` (extraction prompts)

**Example extraction prompt**:
```python
EXTRACTION_PROMPT = """
You are extracting structured information from an Indian government recruitment notification.

Document excerpt:
{document_text}

Extract the following information and format as JSON matching this schema:
{schema}

Important:
- Use exact text from the document
- If information is missing, use null
- For vacancies, extract category-wise breakdown
- For age relaxations, extract all categories mentioned

Output only valid JSON.
"""
```

### Task #6: Setup PostgreSQL/Supabase database with schemas
**What to build**:
- Alembic migration setup
- Initial migration with all tables
- Seed data (sample recruitment notices)
- Database utility functions
- Connection testing
- Index optimization

**Files to create**:
- `backend/alembic/env.py`
- `backend/alembic/versions/001_initial_schema.py`
- `backend/app/core/database_utils.py`
- `backend/scripts/seed_data.py`

**Commands**:
```bash
# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "initial schema"

# Apply migration
alembic upgrade head

# Seed sample data
python scripts/seed_data.py
```

### Task #7: Build React frontend with upload interface
**What to build**:
- Next.js or Vite + React setup
- TypeScript configuration
- Tailwind CSS setup
- Document upload component with drag-and-drop
- Progress indicator
- Error handling and display
- API client with axios/fetch
- Basic routing structure

**Files to create**:
- `frontend/package.json`
- `frontend/tsconfig.json`
- `frontend/tailwind.config.js`
- `frontend/src/components/DocumentUploader.tsx`
- `frontend/src/services/api.ts`
- `frontend/src/App.tsx`

---

## 📋 Phase 2: RAG and Multilingual Chat (Week 2)

**Goal**: Enable Q&A with citations in Marathi, Hindi, and English.

### Task #8: Implement semantic chunking and embeddings
**What to build**:
- Section-aware chunking (don't split mid-section)
- Chunk size optimization (512 tokens with 50 overlap)
- Metadata preservation (page, section, document_id)
- Multilingual embedding generation (`bge-m3` or `multilingual-e5`)
- FAISS index creation and management
- Embedding caching

**Files to create**:
- `backend/app/core/retrieval/chunker.py`
- `backend/app/core/retrieval/embeddings.py`
- `backend/app/core/retrieval/vector_store.py`

### Task #9: Build LangChain RAG pipeline with citations
**What to build**:
- Dense retrieval (semantic search with embeddings)
- Sparse retrieval (BM25 keyword search)
- Hybrid retrieval combining both
- Cross-encoder reranking
- Citation extraction (page number, quoted text)
- Confidence scoring
- Abstention logic (low confidence → "not mentioned")

**Files to create**:
- `backend/app/core/retrieval/dense_retriever.py`
- `backend/app/core/retrieval/sparse_retriever.py`
- `backend/app/core/retrieval/hybrid_retriever.py`
- `backend/app/core/retrieval/reranker.py`
- `backend/app/core/retrieval/rag_pipeline.py`

### Task #10: Implement LangGraph agent workflow
**What to build**:
- Node: Language detection
- Node: Intent routing (qa | eligibility | dates | checklist)
- Node: Retrieval
- Node: Reranking
- Node: Generation with citations
- Node: Verification (ground checking)
- Node: Translation (if needed)
- State management
- Error recovery

**Files to create**:
- `backend/app/core/agents/graph.py`
- `backend/app/core/agents/nodes/language_detect.py`
- `backend/app/core/agents/nodes/intent_router.py`
- `backend/app/core/agents/nodes/retrieval.py`
- `backend/app/core/agents/nodes/generation.py`
- `backend/app/core/agents/nodes/verification.py`
- `backend/app/core/agents/state.py`

### Task #11: Add Marathi/Hindi/English chat interface
**What to build**:
- Language detection for user questions
- Marathi NER (MahaNER or L3Cube models)
- Hindi NER (multilingual models)
- Translation support (IndicTrans2)
- Multilingual response generation
- Language toggle in frontend
- Chat history display

**Files to create**:
- `backend/app/utils/language.py`
- `backend/app/core/agents/nodes/translation.py`
- `frontend/src/components/ChatInterface.tsx`
- `frontend/src/components/LanguageToggle.tsx`

---

## ⚖️ Phase 3: Eligibility Intelligence (Week 3)

**Goal**: Deterministic + LLM hybrid eligibility evaluation.

### Task #12: Build candidate profile and eligibility engine
**What to build**:
- Candidate profile form in frontend
- Age calculation from DOB and cutoff date
- Category relaxation application (deterministic)
- Qualification matching logic
- Experience validation
- Document requirements identification

**Files to create**:
- `backend/app/core/eligibility/age_calculator.py`
- `backend/app/core/eligibility/qualification_matcher.py`
- `backend/app/core/eligibility/rule_engine.py`
- `frontend/src/components/EligibilityForm.tsx`

**Example age calculation**:
```python
def calculate_eligible_age(
    dob: date,
    cutoff_date: date,
    category: CategoryEnum,
    relaxations: Dict[str, int]
) -> Tuple[int, int, bool]:
    """
    Returns: (actual_age, max_allowed_age, is_eligible)
    """
    age_years = (cutoff_date - dob).days // 365
    relaxation = relaxations.get(category.value, 0)
    max_age = base_max_age + relaxation
    return age_years, max_age, age_years <= max_age
```

### Task #13: Implement category and disability provisions module
**What to build**:
- SC/ST/OBC/EWS relaxation rules
- Horizontal vs vertical reservation explanation
- PwBD (disability) provisions
- Disability percentage validation
- Ex-serviceman benefits
- Cumulative relaxation handling

**Files to create**:
- `backend/app/core/eligibility/category_rules.py`
- `backend/app/core/eligibility/disability_handler.py`
- `backend/app/core/eligibility/reservation_explainer.py`

### Task #14: Build recruitment discovery agent
**What to build**:
- Web scraper for official portals (UPSC, NCS, MPSC, Employment News)
- URL extraction and validation
- PDF download from official sites
- Deduplication logic
- Change detection for corrigendums
- Categorization (by department, qualification, state)
- Rate limiting and robots.txt compliance

**Files to create**:
- `backend/app/core/discovery/scraper.py`
- `backend/app/core/discovery/pdf_downloader.py`
- `backend/app/core/discovery/categorizer.py`
- `backend/app/core/discovery/change_detector.py`

### Task #15: Create eligibility report generator
**What to build**:
- Criterion-by-criterion evaluation display
- Citation-backed explanations (LLM generated)
- Required documents checklist
- Warnings for edge cases
- Recommendations
- PDF report generation (reportlab)
- .ics calendar export for important dates

**Files to create**:
- `backend/app/core/eligibility/report_generator.py`
- `backend/app/core/eligibility/document_checklist.py`
- `backend/app/utils/calendar_export.py`
- `frontend/src/components/EligibilityReport.tsx`

---

## 📊 Phase 4: Evaluation and Deployment (Week 4)

**Goal**: Measure performance, deploy, and document.

### Task #16: Build ML evaluation pipeline
**What to build**:
- Document classification (engineering, banking, defense, etc.)
- TF-IDF + Logistic Regression baseline
- Fine-tuned transformer comparison
- NER precision/recall/F1 measurement
- Retrieval quality metrics (Hit@K, MRR, nDCG)
- Answer quality evaluation (faithfulness, relevance)

**Files to create**:
- `backend/app/core/evaluation/document_classifier.py`
- `backend/app/core/evaluation/ner_evaluator.py`
- `backend/app/core/evaluation/retrieval_metrics.py`
- `backend/app/core/evaluation/answer_evaluator.py`
- `notebooks/01_classification_experiments.ipynb`
- `notebooks/02_ner_evaluation.ipynb`

### Task #17: Create evaluation dataset and metrics dashboard
**What to build**:
- 50+ labeled recruitment notices (PDF + ground truth JSON)
- 100+ Q&A pairs (English, Hindi, Marathi)
- Evaluation test suite
- Metrics dashboard (Streamlit or Gradio)
- Comparison charts (retrieval methods, Marathi vs English)
- Latency measurements

**Files to create**:
- `data/evaluation/labeled_notices.json`
- `data/evaluation/qa_pairs.json`
- `data/evaluation/ground_truth_extractions.json`
- `backend/scripts/run_evaluation.py`
- `backend/app/core/evaluation/dashboard.py`

**Metrics to track**:
- Retrieval: Hit@5, MRR, nDCG@10
- Extraction: Field-level F1, Overall accuracy
- Generation: Faithfulness, Answer relevance, Citation accuracy
- Multilingual: Marathi vs English accuracy gap
- Eligibility: Accuracy, False positive rate
- Performance: Latency (p50, p95, p99)

### Task #18: Write comprehensive documentation and README
**What to build**:
- Updated README with actual metrics
- Architecture diagrams (draw.io or Mermaid)
- API documentation examples
- Deployment guide
- Troubleshooting guide
- Demo GIF/video
- Resume bullets with real numbers
- Interview pitch script

**Files to update**:
- `README.md` (add metrics)
- `ARCHITECTURE.md` (new)
- `API_GUIDE.md` (new)
- `DEPLOYMENT.md` (new)
- `TROUBLESHOOTING.md` (new)

### Task #19: Deploy to Render (backend) + Vercel (frontend) + Supabase (DB)
**What to build**:
- Render deployment configuration
- Vercel deployment configuration
- Supabase setup and migration
- Environment variable management
- Health check monitoring
- Error tracking (Sentry)
- Analytics (optional)

**Files to create**:
- `render.yaml`
- `vercel.json`
- `DEPLOYMENT.md`

**Deployment steps**:
1. Create Supabase project → Apply migrations
2. Deploy backend to Render → Set env vars → Test health check
3. Deploy frontend to Vercel → Set API URL → Test upload
4. Add custom domain (optional)
5. Setup monitoring

---

## 🎯 Success Criteria

### Phase 1 Complete When:
- ✅ PDF upload works with validation
- ✅ Text extraction handles both digital and scanned PDFs
- ✅ OCR processes Marathi/Hindi text correctly
- ✅ Structured extraction returns valid Pydantic models
- ✅ All data stored in PostgreSQL
- ✅ Frontend can upload and view extraction results

### Phase 2 Complete When:
- ✅ Questions answered with page-level citations
- ✅ Marathi/Hindi questions work correctly
- ✅ Abstention works for unanswerable questions
- ✅ Retrieval Hit@5 > 80%
- ✅ LangGraph agent handles all question types
- ✅ Chat interface is functional

### Phase 3 Complete When:
- ✅ Eligibility calculation is deterministic and accurate
- ✅ All category relaxations handled correctly
- ✅ Report includes citations for every criterion
- ✅ Document checklist is complete
- ✅ Calendar export works
- ✅ Eligibility accuracy > 95%

### Phase 4 Complete When:
- ✅ All metrics measured and documented
- ✅ Evaluation dataset complete (50+ notices, 100+ QA pairs)
- ✅ Application deployed and accessible
- ✅ Documentation complete with examples
- ✅ Demo video recorded
- ✅ Ready for portfolio presentation

---

## 📈 Metrics Targets

**Retrieval Performance**:
- Hit@5: > 85%
- MRR: > 0.75
- Latency (p95): < 500ms

**Extraction Accuracy**:
- Field-level F1: > 0.85
- Complete extraction accuracy: > 75%

**Answer Quality**:
- Faithfulness: > 0.90
- Answer relevance: > 0.85
- Citation accuracy: > 90%

**Multilingual Performance**:
- Marathi accuracy: Within 10% of English
- Hindi accuracy: Within 10% of English

**Eligibility Engine**:
- Overall accuracy: > 95%
- False positive rate: < 2% (critical)

**System Performance**:
- End-to-end latency: < 3 seconds
- Document processing: < 30 seconds for 100-page PDF

---

## 🛠️ Development Tips

1. **Build incrementally**: Complete one task fully before moving to next
2. **Test frequently**: Write unit tests as you build each module
3. **Use notebooks**: Experiment in Jupyter before implementing in code
4. **Keep logs detailed**: You'll need them for debugging
5. **Cache aggressively**: Embeddings and LLM calls are expensive
6. **Measure everything**: Add timing and logging to all major functions
7. **Document as you go**: Write docstrings immediately
8. **Git commit often**: Small, focused commits with clear messages

---

## 📅 Estimated Timeline

- **Phase 1**: 5-7 days (document processing)
- **Phase 2**: 5-7 days (RAG and agents)
- **Phase 3**: 4-5 days (eligibility engine)
- **Phase 4**: 3-4 days (evaluation and deployment)

**Total**: 3-4 weeks for complete implementation

---

## 🎓 Learning Resources

**LangChain & LangGraph**:
- LangChain Docs: https://python.langchain.com/docs/get_started/introduction
- LangGraph Tutorial: https://langchain-ai.github.io/langgraph/

**RAG Best Practices**:
- Advanced RAG Techniques: https://arxiv.org/abs/2312.10997
- Retrieval Evaluation: https://arxiv.org/abs/2308.07107

**Marathi NLP**:
- L3Cube MahaNLP: https://github.com/l3cube-pune/MarathiNLP
- IndicTrans2: https://github.com/AI4Bharat/IndicTrans2

**FastAPI**:
- Official Tutorial: https://fastapi.tiangolo.com/tutorial/

---

**Current Status**: ✅ Phase 1 Setup Complete → Ready for Implementation

**Next Task**: Task #2 - Build FastAPI backend with document ingestion endpoints

---

Good luck with the build! 🚀

"""
Quick setup test script for BharatGov AI.

Run this to verify your environment is configured correctly.
"""

import sys
from pathlib import Path

print("🔍 BharatGov AI - Setup Verification\n")
print("=" * 60)

# Test 1: Python version
print("\n1. Python Version:")
print(f"   ✓ Python {sys.version}")
if sys.version_info < (3, 11):
    print("   ⚠️  Warning: Python 3.11+ recommended")

# Test 2: Import core dependencies
print("\n2. Core Dependencies:")
dependencies = [
    ("fastapi", "FastAPI"),
    ("uvicorn", "Uvicorn"),
    ("sqlalchemy", "SQLAlchemy"),
    ("pydantic", "Pydantic"),
    ("loguru", "Loguru"),
]

for module, name in dependencies:
    try:
        __import__(module)
        print(f"   ✓ {name}")
    except ImportError:
        print(f"   ✗ {name} - NOT INSTALLED")

# Test 3: PDF processing dependencies
print("\n3. PDF Processing:")
pdf_deps = [
    ("fitz", "PyMuPDF"),
    ("pdfplumber", "pdfplumber"),
    ("PIL", "Pillow"),
]

for module, name in pdf_deps:
    try:
        __import__(module)
        print(f"   ✓ {name}")
    except ImportError:
        print(f"   ✗ {name} - NOT INSTALLED")

# Test 4: OCR dependencies
print("\n4. OCR Support:")
try:
    import pytesseract
    try:
        version = pytesseract.get_tesseract_version()
        print(f"   ✓ Tesseract {version}")
        
        # Check languages
        try:
            langs = pytesseract.get_languages()
            required = ['eng', 'hin', 'mar']
            for lang in required:
                if lang in langs:
                    print(f"   ✓ Language: {lang}")
                else:
                    print(f"   ⚠️  Language missing: {lang}")
        except:
            print("   ⚠️  Could not check Tesseract languages")
    except Exception as e:
        print(f"   ⚠️  Tesseract installed but not configured: {e}")
except ImportError:
    print("   ✗ pytesseract - NOT INSTALLED")

# Test 5: AI/ML dependencies
print("\n5. AI/ML Libraries:")
ml_deps = [
    ("langchain", "LangChain"),
    ("sentence_transformers", "Sentence Transformers"),
    ("faiss", "FAISS"),
]

for module, name in ml_deps:
    try:
        __import__(module)
        print(f"   ✓ {name}")
    except ImportError:
        print(f"   ⚠️  {name} - Optional, not installed")

# Test 6: Database
print("\n6. Database:")
try:
    import asyncpg
    print(f"   ✓ asyncpg (PostgreSQL driver)")
except ImportError:
    print(f"   ✗ asyncpg - NOT INSTALLED")

# Test 7: Configuration
print("\n7. Configuration:")
try:
    from app.config import settings
    print(f"   ✓ Configuration loaded")
    print(f"   • LLM Provider: {settings.llm_provider}")
    print(f"   • Vector DB: {settings.vector_db_type}")
    print(f"   • OCR Languages: {settings.tesseract_languages}")
    
    # Check API key
    llm_config = settings.get_llm_config()
    if llm_config.get('api_key'):
        print(f"   ✓ {settings.llm_provider.upper()} API key configured")
    else:
        print(f"   ⚠️  {settings.llm_provider.upper()} API key not set")
except Exception as e:
    print(f"   ✗ Configuration error: {e}")

# Test 8: Directory structure
print("\n8. Directory Structure:")
dirs = [
    "data/uploads",
    "data/temp",
    "data/documents",
    "data/vector_db",
    "logs"
]

for dir_path in dirs:
    full_path = Path(dir_path)
    if full_path.exists():
        print(f"   ✓ {dir_path}")
    else:
        print(f"   ⚠️  {dir_path} - will be created on startup")

# Test 9: Import application
print("\n9. Application Import:")
try:
    from app.main import app
    print(f"   ✓ FastAPI application loaded")
except Exception as e:
    print(f"   ✗ Application import failed: {e}")

print("\n" + "=" * 60)
print("\n✅ Setup verification complete!")
print("\nNext steps:")
print("1. Install missing dependencies (if any)")
print("2. Configure .env file with API keys")
print("3. Start the server: uvicorn app.main:app --reload")
print("4. Visit http://localhost:8000/docs\n")

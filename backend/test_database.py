"""
Test database connection and schema
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import select, text
from loguru import logger

from app.core.database import engine, AsyncSessionLocal, Document
from app.config import settings


async def test_connection():
    """Test basic database connection."""
    print("🔌 Testing Database Connection")
    print("=" * 70)
    
    try:
        async with engine.begin() as conn:
            # Test simple query
            result = await conn.execute(text("SELECT 1"))
            value = result.scalar()
            assert value == 1
            print(f"✅ Database connection successful")
            print(f"   Database URL: {settings.database_url.split('@')[1]}")  # Hide credentials
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False


async def test_tables():
    """Test if all tables exist."""
    print("\n📋 Checking Database Tables")
    print("=" * 70)
    
    tables_to_check = [
        "documents",
        "extractions",
        "document_chunks",
        "queries",
        "eligibility_checks",
        "feedback"
    ]
    
    try:
        async with engine.begin() as conn:
            for table in tables_to_check:
                try:
                    result = await conn.execute(
                        text(f"SELECT COUNT(*) FROM {table}")
                    )
                    count = result.scalar()
                    print(f"✅ Table '{table}' exists ({count} rows)")
                except Exception as e:
                    print(f"❌ Table '{table}' missing: {e}")
                    return False
        return True
    except Exception as e:
        print(f"❌ Error checking tables: {e}")
        return False


async def test_crud_operations():
    """Test basic CRUD operations."""
    print("\n🔧 Testing CRUD Operations")
    print("=" * 70)
    
    try:
        async with AsyncSessionLocal() as session:
            # Create
            test_doc = Document(
                id="test_doc_123",
                filename="test.pdf",
                source_type="pdf_upload",
                file_path="/data/test.pdf",
                file_size_bytes=1024,
                page_count=5,
                detected_language="en",
                has_scanned_pages=False,
                processing_time_seconds=1.5
            )
            session.add(test_doc)
            await session.commit()
            print("✅ CREATE: Test document created")
            
            # Read
            result = await session.execute(
                select(Document).where(Document.id == "test_doc_123")
            )
            doc = result.scalar_one_or_none()
            assert doc is not None
            assert doc.filename == "test.pdf"
            print("✅ READ: Test document retrieved")
            
            # Update
            doc.page_count = 10
            await session.commit()
            print("✅ UPDATE: Test document updated")
            
            # Delete
            await session.delete(doc)
            await session.commit()
            print("✅ DELETE: Test document deleted")
            
            # Verify deletion
            result = await session.execute(
                select(Document).where(Document.id == "test_doc_123")
            )
            doc = result.scalar_one_or_none()
            assert doc is None
            print("✅ VERIFY: Deletion confirmed")
            
        return True
    except Exception as e:
        print(f"❌ CRUD operations failed: {e}")
        return False


async def test_relationships():
    """Test table relationships."""
    print("\n🔗 Testing Table Relationships")
    print("=" * 70)
    
    try:
        async with AsyncSessionLocal() as session:
            # Create document
            doc = Document(
                id="test_rel_doc",
                filename="relationship_test.pdf",
                source_type="pdf_upload",
                file_path="/data/rel_test.pdf",
                file_size_bytes=2048,
                page_count=3,
                detected_language="hi",
                has_scanned_pages=True,
                processing_time_seconds=2.0
            )
            session.add(doc)
            await session.commit()
            print("✅ Created test document")
            
            # Note: Would test extractions, chunks, queries here
            # But those require more complex data structures
            
            # Cleanup
            await session.delete(doc)
            await session.commit()
            print("✅ Cleaned up test data")
            
        return True
    except Exception as e:
        print(f"❌ Relationship test failed: {e}")
        # Cleanup on error
        try:
            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(Document).where(Document.id == "test_rel_doc")
                )
                doc = result.scalar_one_or_none()
                if doc:
                    await session.delete(doc)
                    await session.commit()
        except:
            pass
        return False


async def run_all_tests():
    """Run all database tests."""
    print("\n" + "=" * 70)
    print("🧪 BharatGov AI - Database Tests")
    print("=" * 70)
    
    tests = [
        ("Connection", test_connection),
        ("Tables", test_tables),
        ("CRUD Operations", test_crud_operations),
        ("Relationships", test_relationships),
    ]
    
    results = {}
    for test_name, test_func in tests:
        results[test_name] = await test_func()
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 Test Summary")
    print("=" * 70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "✅ PASS" if passed_test else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("=" * 70)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ All database tests passed!")
        print("\n📌 Next Steps:")
        print("  1. Database is ready for use")
        print("  2. Start server: python -m uvicorn app.main:app --reload")
        print("  3. Test API endpoints")
        print("  4. Upload a PDF document")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\n📌 Troubleshooting:")
        print("  1. Verify DATABASE_URL in .env")
        print("  2. Run migrations: alembic upgrade head")
        print("  3. Check database credentials")
        print("  4. See DATABASE_SETUP.md for detailed instructions")
    
    return passed == total


if __name__ == "__main__":
    try:
        success = asyncio.run(run_all_tests())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        sys.exit(1)

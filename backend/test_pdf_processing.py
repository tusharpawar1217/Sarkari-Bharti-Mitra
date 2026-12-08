"""
Test PDF processing pipeline.

This script tests the PDF extraction, OCR, and table parsing modules.
"""

import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.document_processor.processor import DocumentProcessor
from loguru import logger

def test_pdf_processing(pdf_path: str):
    """
    Test document processing with a sample PDF.
    
    Args:
        pdf_path: Path to a PDF file to test
    """
    print("=" * 70)
    print("📄 Testing PDF Processing Pipeline")
    print("=" * 70)
    
    if not Path(pdf_path).exists():
        print(f"\n❌ Error: PDF file not found: {pdf_path}")
        print("\nUsage: python test_pdf_processing.py <path_to_pdf>")
        return
    
    try:
        print(f"\n📂 Input File: {pdf_path}")
        print(f"📊 File Size: {Path(pdf_path).stat().st_size / 1024:.2f} KB")
        
        # Initialize processor
        print("\n🔧 Initializing DocumentProcessor...")
        processor = DocumentProcessor()
        
        # Process document
        print("⚙️  Processing document...\n")
        result = processor.process_document(
            file_path=pdf_path,
            filename=Path(pdf_path).name,
            perform_ocr=True
        )
        
        # Display results
        print("\n" + "=" * 70)
        print("✅ PROCESSING COMPLETE")
        print("=" * 70)
        
        print(f"\n📋 Document Information:")
        print(f"   • Document ID: {result.document_id}")
        print(f"   • Filename: {result.filename}")
        print(f"   • Pages: {result.page_count}")
        print(f"   • Language: {result.detected_language}")
        print(f"   • File Size: {result.file_size_bytes / 1024:.2f} KB")
        print(f"   • Processing Time: {result.processing_time_seconds:.2f}s")
        
        print(f"\n📊 Content Statistics:")
        print(f"   • Text Pages: {result.total_text_pages}")
        print(f"   • Scanned Pages: {result.total_scanned_pages}")
        print(f"   • Tables Extracted: {result.total_tables}")
        print(f"   • Total Characters: {result.total_chars:,}")
        print(f"   • Total Words: {result.total_words:,}")
        
        if result.has_scanned_pages:
            print(f"\n🔍 OCR Information:")
            print(f"   • Scanned Pages: {result.scanned_page_numbers}")
            if result.ocr_confidence:
                print(f"   • Average OCR Confidence: {result.ocr_confidence:.2%}")
        
        print(f"\n📄 Page Details:")
        for i, page in enumerate(result.pages[:5]):  # Show first 5 pages
            print(f"\n   Page {page['page_number']}:")
            print(f"      • Has Text: {page['has_text']}")
            print(f"      • Is Scanned: {page['is_scanned']}")
            print(f"      • Characters: {len(page['text'])}")
            if page['text']:
                preview = page['text'][:100].replace('\n', ' ')
                print(f"      • Preview: {preview}...")
        
        if result.total_tables > 0:
            print(f"\n📊 Tables:")
            for table in result.tables[:3]:  # Show first 3 tables
                print(f"\n   Table on Page {table['page_number']}:")
                print(f"      • Rows: {table['row_count']}")
                print(f"      • Columns: {table['column_count']}")
                print(f"      • Headers: {', '.join(table['headers'][:5])}")
        
        print(f"\n💾 Stored at: {result.file_path}")
        
        print("\n" + "=" * 70)
        print("✅ Test completed successfully!")
        print("=" * 70)
        
        return result
        
    except Exception as e:
        print(f"\n❌ Error during processing: {e}")
        logger.exception("Processing failed")
        return None


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_pdf_processing.py <path_to_pdf>")
        print("\nExample:")
        print("  python test_pdf_processing.py ../data/sample_notices/sample_recruitment.pdf")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    test_pdf_processing(pdf_path)

"""
BharatGov AI - Document Processor

Main orchestrator for document processing pipeline.
Coordinates PDF extraction, OCR, table parsing, and text cleaning.
"""

import os
import time
import uuid
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict

from loguru import logger

from app.config import settings
from app.core.document_processor.pdf_extractor import PDFExtractor, PageContent
from app.core.document_processor.ocr_handler import OCRHandler, OCRResult
from app.core.document_processor.table_parser import TableParser, TableData
from app.core.document_processor.language_detector import LanguageDetector
from app.core.document_processor.text_cleaner import TextCleaner
from app.core.document_processor.section_parser import SectionParser, Section


@dataclass
class ProcessedDocument:
    """Complete processed document with all extracted content."""
    document_id: str
    filename: str
    file_path: str
    file_size_bytes: int
    page_count: int
    detected_language: str
    has_scanned_pages: bool
    scanned_page_numbers: List[int]
    processing_time_seconds: float
    
    # Content
    pages: List[Dict]  # Page content with text
    tables: List[Dict]  # Extracted tables
    sections: List[Dict]  # Parsed sections
    metadata: Dict  # PDF metadata
    
    # Statistics
    total_text_pages: int
    total_scanned_pages: int
    total_tables: int
    total_sections: int
    total_chars: int
    total_words: int
    
    # OCR results (if applicable)
    ocr_confidence: Optional[float] = None
    
    # Text cleaning stats
    text_cleaned: bool = False
    chars_removed: int = 0


class DocumentProcessor:
    """
    Main document processing pipeline.
    
    Steps:
    1. PDF text extraction (PyMuPDF)
    2. Scanned page detection
    3. OCR for scanned pages (Tesseract)
    4. Table extraction (pdfplumber)
    5. Text cleaning and normalization
    """
    
    def __init__(self):
        self.pdf_extractor = PDFExtractor()
        self.ocr_handler = OCRHandler()
        self.table_parser = TableParser()
        self.language_detector = LanguageDetector()
        self.text_cleaner = TextCleaner()
        self.section_parser = SectionParser()
        
        # Ensure upload directory exists
        Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
        Path(settings.document_storage_dir).mkdir(parents=True, exist_ok=True)
    
    def process_document(
        self,
        file_path: str,
        filename: str,
        perform_ocr: bool = True,
        document_id: Optional[str] = None,
        store_copy: bool = True
    ) -> ProcessedDocument:
        """
        Process a document through the complete pipeline.
        
        Args:
            file_path: Path to the PDF file
            filename: Original filename
            perform_ocr: Whether to run OCR on scanned pages
            document_id: Optional existing document ID to reuse
            store_copy: Whether to copy the file into permanent storage
            
        Returns:
            ProcessedDocument with all extracted content
        """
        start_time = time.time()
        document_id = document_id or self._generate_document_id()
        
        logger.info(f"Processing document {document_id}: {filename}")
        
        try:
            # Step 1: Extract text from PDF
            logger.info("Step 1: Extracting text from PDF...")
            pages, pdf_metadata = self.pdf_extractor.extract_pdf(file_path)
            
            # Step 2: Identify scanned pages
            scanned_pages = [
                p.page_number - 1  # Convert to 0-indexed
                for p in pages
                if p.is_scanned
            ]
            
            has_scanned_pages = len(scanned_pages) > 0
            
            # Step 3: Run OCR on scanned pages if needed
            ocr_results = {}
            ocr_confidence = None
            
            if has_scanned_pages and perform_ocr:
                logger.info(f"Step 2: Running OCR on {len(scanned_pages)} scanned pages...")
                ocr_results = self._process_scanned_pages(
                    file_path,
                    scanned_pages
                )
                
                # Calculate average OCR confidence
                if ocr_results:
                    confidences = [r.confidence for r in ocr_results.values()]
                    ocr_confidence = sum(confidences) / len(confidences) if confidences else None
                
                # Merge OCR text with page content
                for page_num, ocr_result in ocr_results.items():
                    # Find corresponding page (convert to 1-indexed)
                    for page in pages:
                        if page.page_number == page_num + 1:
                            page.text = ocr_result.text
                            page.confidence = ocr_result.confidence
                            page.has_text = len(ocr_result.text) > 50
                            break
            
            # Step 4: Extract tables
            logger.info("Step 3: Extracting tables...")
            tables = self.table_parser.extract_tables_from_pdf(file_path)
            
            # Step 5: Detect primary language
            logger.info("Step 4: Detecting language...")
            detected_language = self._detect_document_language(pages)
            
            # Step 6: Clean text
            logger.info("Step 5: Cleaning text...")
            pages, chars_removed = self._clean_pages_text(pages, detected_language)
            
            # Step 7: Parse sections
            logger.info("Step 6: Parsing sections...")
            sections = self._parse_sections(pages)
            
            # Step 8: Calculate statistics
            total_chars = sum(len(p.text) for p in pages)
            total_words = sum(len(p.text.split()) for p in pages)
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Store document in permanent location (unless reusing an already stored file)
            stored_path = (
                self._store_document(file_path, document_id, filename)
                if store_copy
                else str(file_path)
            )
            
            processing_time = time.time() - start_time
            
            # Create processed document
            processed_doc = ProcessedDocument(
                document_id=document_id,
                filename=filename,
                file_path=stored_path,
                file_size_bytes=file_size,
                page_count=len(pages),
                detected_language=detected_language,
                has_scanned_pages=has_scanned_pages,
                scanned_page_numbers=scanned_pages,
                processing_time_seconds=processing_time,
                pages=[self._page_to_dict(p) for p in pages],
                tables=[t.to_dict() for t in tables],
                sections=[self._section_to_dict(s) for s in sections],
                metadata=pdf_metadata,
                total_text_pages=sum(1 for p in pages if p.has_text),
                total_scanned_pages=len(scanned_pages),
                total_tables=len(tables),
                total_sections=len(sections),
                total_chars=total_chars,
                total_words=total_words,
                ocr_confidence=ocr_confidence,
                text_cleaned=True,
                chars_removed=chars_removed
            )
            
            logger.info(
                f"✅ Document {document_id} processed successfully: "
                f"{processed_doc.page_count} pages, "
                f"{processed_doc.total_tables} tables, "
                f"{processed_doc.total_chars} chars, "
                f"time: {processing_time:.2f}s"
            )
            
            return processed_doc
            
        except Exception as e:
            logger.exception(f"Error processing document {document_id}: {e}")
            raise
    
    def _process_scanned_pages(
        self,
        pdf_path: str,
        page_numbers: List[int]
    ) -> Dict[int, OCRResult]:
        """
        Process scanned pages with OCR.
        
        Args:
            pdf_path: Path to PDF
            page_numbers: List of page numbers (0-indexed) to process
            
        Returns:
            Dictionary mapping page numbers to OCR results
        """
        ocr_results = {}
        
        for page_num in page_numbers:
            try:
                # Extract page as image
                image = self.pdf_extractor.extract_page_as_image(
                    pdf_path,
                    page_num,
                    dpi=300
                )
                
                # Run OCR
                ocr_result = self.ocr_handler.process_image(
                    image,
                    page_num + 1  # Convert to 1-indexed for display
                )
                
                ocr_results[page_num] = ocr_result
                
            except Exception as e:
                logger.error(f"OCR failed for page {page_num}: {e}")
                continue
        
        return ocr_results
    
    def _detect_document_language(self, pages: List[PageContent]) -> str:
        """
        Detect the primary language of the document.
        
        Uses language detector for better accuracy.
        """
        # Collect text from first few pages
        sample_text = ' '.join([p.text for p in pages[:5] if p.text])
        
        if not sample_text:
            return 'en'
        
        # Use language detector
        try:
            result = self.language_detector.detect(sample_text)
            logger.info(
                f"Detected language: {result.primary_language} "
                f"(confidence: {result.confidence:.2f}, script: {result.script_detected})"
            )
            return result.primary_language
        except Exception as e:
            logger.warning(f"Language detection failed: {e}, defaulting to English")
            return 'en'
    
    def _clean_pages_text(self, pages: List[PageContent], language: str) -> Tuple[List[PageContent], int]:
        """
        Clean text in all pages.
        
        Returns:
            Tuple of (cleaned_pages, total_chars_removed)
        """
        total_chars_removed = 0
        
        for page in pages:
            if page.text:
                original_len = len(page.text)
                
                # Clean text
                cleaned_result = self.text_cleaner.clean(
                    page.text,
                    language=language,
                    remove_urls=True,
                    remove_emails=True,
                    normalize_whitespace=True,
                    normalize_unicode=True,
                    remove_page_numbers=True
                )
                
                page.text = cleaned_result.cleaned_text
                chars_removed = original_len - len(cleaned_result.cleaned_text)
                total_chars_removed += chars_removed
        
        logger.info(f"Text cleaning removed {total_chars_removed} characters")
        return pages, total_chars_removed
    
    def _parse_sections(self, pages: List[PageContent]) -> List[Section]:
        """
        Parse document into logical sections.
        
        Args:
            pages: List of page contents
            
        Returns:
            List of identified sections
        """
        # Combine all page text
        full_text = '\n'.join([p.text for p in pages if p.text])
        
        # Convert pages to dict format for parser
        page_dicts = [self._page_to_dict(p) for p in pages]
        
        # Parse sections
        try:
            sections = self.section_parser.parse_sections(full_text, page_dicts)
            return sections
        except Exception as e:
            logger.warning(f"Section parsing failed: {e}")
            return []
    
    def _store_document(
        self,
        source_path: str,
        document_id: str,
        original_filename: str
    ) -> str:
        """
        Store document in permanent location.
        
        Args:
            source_path: Path to source file
            document_id: Generated document ID
            original_filename: Original filename
            
        Returns:
            Path to stored document
        """
        import shutil
        
        # Create storage path
        storage_dir = Path(settings.document_storage_dir)
        storage_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate stored filename
        extension = Path(original_filename).suffix
        stored_filename = f"{document_id}{extension}"
        stored_path = storage_dir / stored_filename
        
        # Copy file
        shutil.copy2(source_path, stored_path)
        
        logger.debug(f"Stored document at {stored_path}")
        
        return str(stored_path)
    
    def _generate_document_id(self) -> str:
        """Generate unique document ID."""
        return f"doc_{uuid.uuid4().hex[:12]}"
    
    def _page_to_dict(self, page: PageContent) -> Dict:
        """Convert PageContent to dictionary."""
        return {
            'page_number': page.page_number,
            'text': page.text,
            'has_text': page.has_text,
            'is_scanned': page.is_scanned,
            'image_count': page.image_count,
            'table_count': page.table_count,
            'confidence': page.confidence,
            'metadata': page.metadata
        }
    
    def _section_to_dict(self, section: Section) -> Dict:
        """Convert Section to dictionary."""
        return {
            'title': section.title,
            'content': section.content,
            'start_line': section.start_line,
            'end_line': section.end_line,
            'section_type': section.section_type,
            'confidence': section.confidence,
            'page_numbers': section.page_numbers
        }


# Convenience function
def process_pdf(
    file_path: str,
    filename: str,
    perform_ocr: bool = True
) -> ProcessedDocument:
    """
    Process a PDF document.
    
    Args:
        file_path: Path to PDF file
        filename: Original filename
        perform_ocr: Whether to run OCR
        
    Returns:
        ProcessedDocument with all extracted content
    """
    processor = DocumentProcessor()
    return processor.process_document(file_path, filename, perform_ocr)

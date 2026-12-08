"""
BharatGov AI - PDF Text Extraction

Extract text from PDF files using PyMuPDF with fallback strategies.
Handles both digital and scanned PDFs.
"""

import io
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

import fitz  # PyMuPDF
from loguru import logger
from PIL import Image


@dataclass
class PageContent:
    """Content extracted from a single PDF page."""
    page_number: int
    text: str
    has_text: bool
    is_scanned: bool
    image_count: int
    table_count: int
    confidence: float = 1.0
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class PDFExtractor:
    """
    Extract text and metadata from PDF files.
    
    Features:
    - Text extraction from digital PDFs
    - Detection of scanned pages
    - Image extraction for OCR
    - Table boundary detection
    - Page-level metadata
    """
    
    def __init__(self):
        self.min_text_length = 50  # Minimum chars to consider page as text-based
        self.min_confidence = 0.6
    
    def extract_pdf(self, pdf_path: str) -> Tuple[List[PageContent], Dict]:
        """
        Extract all content from a PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Tuple of (page_contents, pdf_metadata)
        """
        logger.info(f"Extracting PDF: {pdf_path}")
        
        try:
            doc = fitz.open(pdf_path)
            
            # Extract PDF metadata
            pdf_metadata = self._extract_metadata(doc)
            
            # Extract content from each page
            pages = []
            for page_num in range(len(doc)):
                page_content = self._extract_page(doc, page_num)
                pages.append(page_content)
            
            doc.close()
            
            # Calculate statistics
            total_text_pages = sum(1 for p in pages if p.has_text)
            total_scanned_pages = sum(1 for p in pages if p.is_scanned)
            
            logger.info(
                f"Extracted {len(pages)} pages: "
                f"{total_text_pages} text-based, {total_scanned_pages} scanned"
            )
            
            pdf_metadata['total_pages'] = len(pages)
            pdf_metadata['text_pages'] = total_text_pages
            pdf_metadata['scanned_pages'] = total_scanned_pages
            
            return pages, pdf_metadata
            
        except Exception as e:
            logger.error(f"Error extracting PDF {pdf_path}: {e}")
            raise
    
    def _extract_page(self, doc: fitz.Document, page_num: int) -> PageContent:
        """Extract content from a single page."""
        try:
            page = doc[page_num]
            
            # Extract text
            text = page.get_text("text")
            text_clean = text.strip()
            
            # Check if page has meaningful text
            has_text = len(text_clean) > self.min_text_length
            
            # Detect if page is likely scanned
            is_scanned = self._is_scanned_page(page, text_clean)
            
            # Count images and tables
            image_count = len(page.get_images(full=True))
            table_count = self._detect_tables(page)
            
            # Extract metadata
            metadata = {
                'width': page.rect.width,
                'height': page.rect.height,
                'rotation': page.rotation,
                'char_count': len(text_clean)
            }
            
            return PageContent(
                page_number=page_num + 1,  # 1-indexed for user display
                text=text_clean,
                has_text=has_text,
                is_scanned=is_scanned,
                image_count=image_count,
                table_count=table_count,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error extracting page {page_num}: {e}")
            # Return empty page content
            return PageContent(
                page_number=page_num + 1,
                text="",
                has_text=False,
                is_scanned=True,
                image_count=0,
                table_count=0
            )
    
    def _is_scanned_page(self, page: fitz.Page, text: str) -> bool:
        """
        Detect if a page is scanned (image-based) rather than text-based.
        
        Heuristics:
        - Very little extracted text
        - High image-to-text ratio
        - Large images covering most of page
        """
        # If page has reasonable amount of text, it's likely digital
        if len(text) > self.min_text_length * 2:
            return False
        
        # Check images
        images = page.get_images(full=True)
        if len(images) == 0:
            return False
        
        # If page has large images and little text, likely scanned
        page_area = page.rect.width * page.rect.height
        
        for img in images:
            try:
                xref = img[0]
                base_image = page.parent.extract_image(xref)
                image_area = base_image["width"] * base_image["height"]
                
                # If image covers > 70% of page and text is minimal, it's scanned
                if image_area > (page_area * 0.7) and len(text) < self.min_text_length:
                    return True
            except:
                continue
        
        return False
    
    def _detect_tables(self, page: fitz.Page) -> int:
        """
        Simple table detection heuristic.
        
        Looks for patterns that suggest tabular structure:
        - Horizontal and vertical lines
        - Grid-like text arrangement
        
        Note: For better table extraction, use pdfplumber (see table_parser.py)
        """
        # Count horizontal and vertical lines
        drawings = page.get_drawings()
        
        h_lines = 0
        v_lines = 0
        
        for drawing in drawings:
            for item in drawing["items"]:
                if item[0] == "l":  # Line
                    x0, y0, x1, y1 = item[1:5]
                    # Horizontal line
                    if abs(y1 - y0) < 2 and abs(x1 - x0) > 50:
                        h_lines += 1
                    # Vertical line
                    elif abs(x1 - x0) < 2 and abs(y1 - y0) > 50:
                        v_lines += 1
        
        # If we have both horizontal and vertical lines, likely a table
        if h_lines >= 3 and v_lines >= 2:
            return 1
        
        return 0
    
    def _extract_metadata(self, doc: fitz.Document) -> Dict:
        """Extract PDF metadata."""
        metadata = doc.metadata or {}
        
        return {
            'title': metadata.get('title', ''),
            'author': metadata.get('author', ''),
            'subject': metadata.get('subject', ''),
            'keywords': metadata.get('keywords', ''),
            'creator': metadata.get('creator', ''),
            'producer': metadata.get('producer', ''),
            'creation_date': metadata.get('creationDate', ''),
            'modification_date': metadata.get('modDate', ''),
            'page_count': len(doc)
        }
    
    def extract_page_images(
        self,
        pdf_path: str,
        page_numbers: List[int]
    ) -> Dict[int, List[Image.Image]]:
        """
        Extract images from specific pages for OCR processing.
        
        Args:
            pdf_path: Path to PDF file
            page_numbers: List of page numbers (0-indexed) to extract
            
        Returns:
            Dictionary mapping page numbers to lists of PIL Images
        """
        logger.info(f"Extracting images from {len(page_numbers)} pages")
        
        try:
            doc = fitz.open(pdf_path)
            page_images = {}
            
            for page_num in page_numbers:
                if page_num >= len(doc):
                    logger.warning(f"Page {page_num} out of range")
                    continue
                
                page = doc[page_num]
                images = []
                
                # Method 1: Extract embedded images
                for img_index, img in enumerate(page.get_images(full=True)):
                    try:
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        
                        # Convert to PIL Image
                        pil_image = Image.open(io.BytesIO(image_bytes))
                        images.append(pil_image)
                    except Exception as e:
                        logger.warning(f"Failed to extract image {img_index} from page {page_num}: {e}")
                
                # Method 2: Render entire page as image (fallback)
                if not images:
                    # Render page at 300 DPI for good OCR quality
                    mat = fitz.Matrix(300/72, 300/72)
                    pix = page.get_pixmap(matrix=mat)
                    img_bytes = pix.tobytes("png")
                    pil_image = Image.open(io.BytesIO(img_bytes))
                    images.append(pil_image)
                
                page_images[page_num] = images
            
            doc.close()
            
            total_images = sum(len(imgs) for imgs in page_images.values())
            logger.info(f"Extracted {total_images} images from {len(page_images)} pages")
            
            return page_images
            
        except Exception as e:
            logger.error(f"Error extracting images: {e}")
            raise
    
    def extract_page_as_image(
        self,
        pdf_path: str,
        page_num: int,
        dpi: int = 300
    ) -> Image.Image:
        """
        Render a single page as a high-resolution image for OCR.
        
        Args:
            pdf_path: Path to PDF file
            page_num: Page number (0-indexed)
            dpi: Resolution in DPI (300 recommended for OCR)
            
        Returns:
            PIL Image of the page
        """
        try:
            doc = fitz.open(pdf_path)
            page = doc[page_num]
            
            # Calculate zoom factor for desired DPI
            zoom = dpi / 72  # 72 is default DPI
            mat = fitz.Matrix(zoom, zoom)
            
            # Render page to pixmap
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img_bytes = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_bytes))
            
            doc.close()
            
            logger.debug(f"Rendered page {page_num} at {dpi} DPI: {img.size}")
            
            return img
            
        except Exception as e:
            logger.error(f"Error rendering page {page_num}: {e}")
            raise


def extract_text_from_pdf(pdf_path: str) -> Tuple[List[PageContent], Dict]:
    """
    Convenience function to extract text from PDF.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Tuple of (page_contents, pdf_metadata)
    """
    extractor = PDFExtractor()
    return extractor.extract_pdf(pdf_path)

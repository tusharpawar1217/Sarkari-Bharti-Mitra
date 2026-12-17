"""
BharatGov AI - OCR Handler

Tesseract OCR for scanned PDF pages with Marathi, Hindi, and English support.
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

import pytesseract
from PIL import Image
from loguru import logger

from app.config import settings


@dataclass
class OCRResult:
    """Result of OCR processing for a page."""
    page_number: int
    text: str
    confidence: float
    language: str
    word_count: int
    char_count: int
    processing_time_seconds: float = 0.0


class OCRHandler:
    """
    Handle OCR processing using Tesseract.
    
    Supports:
    - Marathi (mar)
    - Hindi (hin)
    - English (eng)
    - Multi-language detection and processing
    """
    
    def __init__(self):
        # Set Tesseract path from config or auto-detect installed binary
        resolved_cmd = self._resolve_tesseract_cmd()
        if resolved_cmd:
            pytesseract.pytesseract.tesseract_cmd = resolved_cmd
        
        self.languages = settings.tesseract_languages
        self.confidence_threshold = settings.ocr_confidence_threshold
        
        # Verify Tesseract installation
        self._verify_tesseract()

    def _resolve_tesseract_cmd(self) -> Optional[str]:
        """Resolve a valid Tesseract executable path across platforms."""
        configured = (settings.tesseract_cmd or "").strip()
        if configured:
            if Path(configured).is_file():
                return configured
            which_configured = shutil.which(configured)
            if which_configured:
                return which_configured

        which_default = shutil.which("tesseract")
        if which_default:
            return which_default

        candidates = [
            Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
            Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
            Path.home() / "AppData" / "Local" / "Programs" / "Tesseract-OCR" / "tesseract.exe",
            Path("/usr/bin/tesseract"),
        ]
        for candidate in candidates:
            if candidate.is_file():
                return str(candidate)

        return configured or None
    
    def _verify_tesseract(self):
        """Verify Tesseract is installed and accessible."""
        try:
            version = pytesseract.get_tesseract_version()
            logger.info(f"Tesseract version: {version}")
            
            # Check available languages
            langs = pytesseract.get_languages()
            logger.info(f"Available Tesseract languages: {langs}")
            
            # Verify required languages
            required = ['eng', 'hin', 'mar']
            missing = [lang for lang in required if lang not in langs]
            if missing:
                logger.warning(
                    f"Missing Tesseract languages: {missing}. "
                    "Some features may not work correctly."
                )
        except Exception as e:
            logger.error(f"Tesseract verification failed: {e}")
            logger.warning("OCR functionality will be limited")
    
    def process_image(
        self,
        image: Image.Image,
        page_number: int,
        language: Optional[str] = None
    ) -> OCRResult:
        """
        Process a single image with OCR.
        
        Args:
            image: PIL Image to process
            page_number: Page number for reference
            language: Language hint (None for auto-detect)
            
        Returns:
            OCRResult with extracted text and confidence
        """
        import time
        start_time = time.time()
        
        try:
            # Use specified language or default multilingual
            lang = language or self.languages
            
            logger.debug(f"Running OCR on page {page_number} with language: {lang}")
            
            # Preprocess image for better OCR
            processed_image = self._preprocess_image(image)
            
            # Extract text with confidence scores
            ocr_data = pytesseract.image_to_data(
                processed_image,
                lang=lang,
                output_type=pytesseract.Output.DICT
            )
            
            # Extract text
            text = pytesseract.image_to_string(processed_image, lang=lang)
            
            # Calculate average confidence
            confidences = [
                float(conf) for conf in ocr_data['conf']
                if conf != '-1'  # -1 means no confidence score
            ]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            avg_confidence = avg_confidence / 100.0  # Convert to 0-1 range
            
            # Clean text
            text_clean = self._clean_ocr_text(text)
            
            processing_time = time.time() - start_time
            
            result = OCRResult(
                page_number=page_number,
                text=text_clean,
                confidence=avg_confidence,
                language=lang,
                word_count=len(text_clean.split()),
                char_count=len(text_clean),
                processing_time_seconds=processing_time
            )
            
            logger.info(
                f"OCR page {page_number}: {result.char_count} chars, "
                f"confidence {result.confidence:.2f}, time {processing_time:.2f}s"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"OCR failed for page {page_number}: {e}")
            # Return empty result
            return OCRResult(
                page_number=page_number,
                text="",
                confidence=0.0,
                language=lang or self.languages,
                word_count=0,
                char_count=0,
                processing_time_seconds=time.time() - start_time
            )
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for better OCR results.
        
        Steps:
        - Convert to grayscale
        - Enhance contrast
        - Denoise
        - Binarization (threshold)
        """
        try:
            # Convert to grayscale
            if image.mode != 'L':
                image = image.convert('L')
            
            # TODO: Add more preprocessing
            # - Deskewing
            # - Noise removal
            # - Contrast enhancement
            # For now, return grayscale image
            
            return image
            
        except Exception as e:
            logger.warning(f"Image preprocessing failed: {e}")
            return image
    
    def _clean_ocr_text(self, text: str) -> str:
        """
        Clean OCR output text.
        
        - Remove extra whitespace
        - Fix common OCR errors
        - Normalize line endings
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove multiple consecutive newlines
        while '\n\n\n' in text:
            text = text.replace('\n\n\n', '\n\n')
        
        return text.strip()
    
    def process_multiple_images(
        self,
        images: List[Image.Image],
        page_numbers: List[int],
        language: Optional[str] = None
    ) -> List[OCRResult]:
        """
        Process multiple images in batch.
        
        Args:
            images: List of PIL Images
            page_numbers: Corresponding page numbers
            language: Language hint
            
        Returns:
            List of OCRResults
        """
        results = []
        
        for image, page_num in zip(images, page_numbers):
            result = self.process_image(image, page_num, language)
            results.append(result)
        
        return results
    
    def detect_language(self, image: Image.Image) -> str:
        """
        Detect the primary language in an image.
        
        Returns language code: 'eng', 'hin', 'mar', or 'eng+hin+mar'
        """
        try:
            # Try OCR with each language and compare confidence
            languages = ['eng', 'hin', 'mar']
            confidences = {}
            
            for lang in languages:
                try:
                    data = pytesseract.image_to_data(
                        image,
                        lang=lang,
                        output_type=pytesseract.Output.DICT
                    )
                    
                    confs = [
                        float(c) for c in data['conf']
                        if c != '-1'
                    ]
                    
                    if confs:
                        confidences[lang] = sum(confs) / len(confs)
                    else:
                        confidences[lang] = 0.0
                        
                except Exception as e:
                    logger.debug(f"Language detection failed for {lang}: {e}")
                    confidences[lang] = 0.0
            
            # Return language with highest confidence
            if confidences:
                best_lang = max(confidences, key=confidences.get)
                logger.debug(f"Detected language: {best_lang} (confidence: {confidences[best_lang]:.1f})")
                return best_lang
            
            # Default to multilingual
            return 'eng+hin+mar'
            
        except Exception as e:
            logger.warning(f"Language detection failed: {e}")
            return 'eng+hin+mar'
    
    def is_ocr_quality_good(self, result: OCRResult) -> bool:
        """
        Check if OCR result quality is acceptable.
        
        Args:
            result: OCRResult to evaluate
            
        Returns:
            True if quality is good enough to use
        """
        # Check confidence threshold
        if result.confidence < (self.confidence_threshold / 100.0):
            return False
        
        # Check if we got reasonable amount of text
        if result.char_count < 50:
            return False
        
        return True


def perform_ocr(
    image: Image.Image,
    page_number: int,
    language: Optional[str] = None
) -> OCRResult:
    """
    Convenience function to perform OCR on an image.
    
    Args:
        image: PIL Image
        page_number: Page number for reference
        language: Language hint (None for auto-detect)
        
    Returns:
        OCRResult with extracted text
    """
    handler = OCRHandler()
    return handler.process_image(image, page_number, language)

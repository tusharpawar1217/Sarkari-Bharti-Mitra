"""
BharatGov AI - Language Detection

Detect language of text using multiple methods for better accuracy.
"""

import re
from typing import Dict, Optional, Tuple
from dataclasses import dataclass

from loguru import logger

try:
    from langdetect import detect, detect_langs, LangDetectException
    LANGDETECT_AVAILABLE = True
except ImportError:
    logger.warning("langdetect not available, using fallback detection")
    LANGDETECT_AVAILABLE = False


@dataclass
class LanguageDetectionResult:
    """Language detection result."""
    primary_language: str  # ISO 639-1 code (en, hi, mr)
    confidence: float  # 0.0 to 1.0
    script_detected: str  # devanagari, latin, mixed
    has_hindi: bool
    has_marathi: bool
    has_english: bool


class LanguageDetector:
    """
    Detect language of text with special handling for Indian languages.
    
    Supports:
    - English (en)
    - Hindi (hi)
    - Marathi (mr)
    - Mixed language documents
    """
    
    def __init__(self):
        # Unicode ranges
        self.devanagari_range = (0x0900, 0x097F)
        self.latin_range = (0x0041, 0x007A)
        
        # Common Hindi words
        self.hindi_markers = [
            'है', 'हैं', 'का', 'की', 'के', 'में', 'से', 'को', 'और', 'या',
            'यह', 'वह', 'आप', 'मैं', 'हम', 'तुम', 'पर', 'लिए', 'साथ'
        ]
        
        # Common Marathi words (distinct from Hindi)
        self.marathi_markers = [
            'आहे', 'आहेत', 'या', 'येथे', 'त्या', 'ते', 'ती', 'हा', 'ही', 'हे',
            'असे', 'करणे', 'होते', 'होता', 'होती', 'व', 'किंवा', 'म्हणजे'
        ]
    
    def detect(self, text: str) -> LanguageDetectionResult:
        """
        Detect language of text.
        
        Args:
            text: Input text
            
        Returns:
            LanguageDetectionResult with detected language and confidence
        """
        if not text or len(text.strip()) < 10:
            return LanguageDetectionResult(
                primary_language='en',
                confidence=0.0,
                script_detected='unknown',
                has_hindi=False,
                has_marathi=False,
                has_english=False
            )
        
        # Method 1: Script-based detection
        script_analysis = self._analyze_script(text)
        
        # Method 2: Word marker detection
        word_analysis = self._analyze_words(text)
        
        # Method 3: Library-based detection (if available)
        library_result = None
        if LANGDETECT_AVAILABLE:
            library_result = self._detect_with_library(text)
        
        # Combine results
        result = self._combine_results(script_analysis, word_analysis, library_result)
        
        logger.debug(
            f"Language detected: {result.primary_language} "
            f"(confidence: {result.confidence:.2f}, script: {result.script_detected})"
        )
        
        return result
    
    def _analyze_script(self, text: str) -> Dict:
        """Analyze character script distribution."""
        devanagari_count = 0
        latin_count = 0
        total_chars = 0
        
        for char in text:
            code_point = ord(char)
            
            # Check Devanagari
            if self.devanagari_range[0] <= code_point <= self.devanagari_range[1]:
                devanagari_count += 1
                total_chars += 1
            
            # Check Latin
            elif (self.latin_range[0] <= code_point <= self.latin_range[1]) or \
                 (0x0061 <= code_point <= 0x007A):  # lowercase
                latin_count += 1
                total_chars += 1
        
        if total_chars == 0:
            return {'script': 'unknown', 'devanagari_ratio': 0.0, 'latin_ratio': 0.0}
        
        devanagari_ratio = devanagari_count / total_chars
        latin_ratio = latin_count / total_chars
        
        # Determine primary script
        if devanagari_ratio > 0.3:
            script = 'devanagari'
        elif latin_ratio > 0.5:
            script = 'latin'
        elif devanagari_ratio > 0.1 and latin_ratio > 0.3:
            script = 'mixed'
        else:
            script = 'unknown'
        
        return {
            'script': script,
            'devanagari_ratio': devanagari_ratio,
            'latin_ratio': latin_ratio
        }
    
    def _analyze_words(self, text: str) -> Dict:
        """Analyze word markers for language detection."""
        # Count Hindi markers
        hindi_matches = sum(1 for marker in self.hindi_markers if marker in text)
        
        # Count Marathi markers
        marathi_matches = sum(1 for marker in self.marathi_markers if marker in text)
        
        return {
            'hindi_markers': hindi_matches,
            'marathi_markers': marathi_matches,
            'has_hindi': hindi_matches > 0,
            'has_marathi': marathi_matches > 0
        }
    
    def _detect_with_library(self, text: str) -> Optional[Tuple[str, float]]:
        """Use langdetect library for detection."""
        try:
            # Get language with confidence
            langs = detect_langs(text)
            if langs:
                top_lang = langs[0]
                return (top_lang.lang, top_lang.prob)
        except LangDetectException:
            pass
        
        return None
    
    def _combine_results(
        self,
        script_analysis: Dict,
        word_analysis: Dict,
        library_result: Optional[Tuple[str, float]]
    ) -> LanguageDetectionResult:
        """Combine all detection methods for final result."""
        
        script = script_analysis['script']
        devanagari_ratio = script_analysis['devanagari_ratio']
        
        has_hindi = word_analysis['has_hindi']
        has_marathi = word_analysis['has_marathi']
        hindi_markers = word_analysis['hindi_markers']
        marathi_markers = word_analysis['marathi_markers']
        
        # Initialize has_english
        has_english = False
        
        # Determine primary language
        confidence = 0.5
        
        if script == 'devanagari':
            # Devanagari script detected - Hindi or Marathi
            if marathi_markers > hindi_markers:
                primary_language = 'mr'
                confidence = min(0.9, 0.5 + (marathi_markers * 0.1))
                has_marathi = True
            else:
                primary_language = 'hi'
                confidence = min(0.9, 0.5 + (hindi_markers * 0.1))
                has_hindi = True
        
        elif script == 'latin':
            # Latin script - likely English
            primary_language = 'en'
            confidence = 0.8
            has_english = True
        
        elif script == 'mixed':
            # Mixed script - multilingual document
            if library_result and library_result[0] in ['en', 'hi', 'mr']:
                primary_language = library_result[0]
                confidence = library_result[1]
            elif devanagari_ratio > 0.2:
                # Significant Devanagari, default to Hindi
                primary_language = 'hi'
                confidence = 0.6
            else:
                primary_language = 'en'
                confidence = 0.6
            
            has_english = True
            has_hindi = devanagari_ratio > 0.1 or hindi_markers > 0
            has_marathi = marathi_markers > 0
        
        else:
            # Unknown - default to English
            primary_language = 'en'
            confidence = 0.3
            has_english = True
        
        # Use library result if it's confident and matches script analysis
        if library_result and library_result[1] > 0.9:
            lang_code = library_result[0]
            # Map library codes to our supported languages
            if lang_code in ['en', 'hi', 'mr']:
                primary_language = lang_code
                confidence = library_result[1]
        
        return LanguageDetectionResult(
            primary_language=primary_language,
            confidence=confidence,
            script_detected=script,
            has_hindi=has_hindi,
            has_marathi=has_marathi,
            has_english=has_english
        )
    
    def detect_language_per_section(self, sections: Dict[str, str]) -> Dict[str, LanguageDetectionResult]:
        """
        Detect language for each section of a document.
        
        Args:
            sections: Dictionary mapping section names to text
            
        Returns:
            Dictionary mapping section names to detection results
        """
        results = {}
        
        for section_name, section_text in sections.items():
            if section_text and len(section_text.strip()) > 20:
                results[section_name] = self.detect(section_text)
            else:
                results[section_name] = LanguageDetectionResult(
                    primary_language='unknown',
                    confidence=0.0,
                    script_detected='unknown',
                    has_hindi=False,
                    has_marathi=False,
                    has_english=False
                )
        
        return results


def detect_language(text: str) -> LanguageDetectionResult:
    """
    Convenience function to detect language.
    
    Args:
        text: Input text
        
    Returns:
        LanguageDetectionResult
    """
    detector = LanguageDetector()
    return detector.detect(text)

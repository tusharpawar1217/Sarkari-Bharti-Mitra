"""
BharatGov AI - Text Cleaning and Normalization

Clean and normalize extracted text for better processing.
"""

import re
import unicodedata
from typing import List, Dict, Optional
from dataclasses import dataclass

from loguru import logger


@dataclass
class CleanedText:
    """Cleaned text result."""
    original_text: str
    cleaned_text: str
    removed_patterns: List[str]
    char_count_before: int
    char_count_after: int
    cleaning_applied: List[str]


class TextCleaner:
    """
    Clean and normalize extracted text.
    
    Handles:
    - Whitespace normalization
    - Unicode normalization
    - Header/footer removal
    - Page number removal
    - Watermark removal
    - Special character handling
    - Devanagari text cleaning
    """
    
    def __init__(self):
        # Patterns to remove
        self.patterns_to_remove = {
            'page_numbers': [
                r'Page\s+\d+\s+of\s+\d+',
                r'पृष्ठ\s+\d+',
                r'पेज\s+\d+',
                r'^\d+$',  # Line with just a number
            ],
            'watermarks': [
                r'DRAFT',
                r'CONFIDENTIAL',
                r'FOR OFFICIAL USE ONLY',
                r'मसुदा',
            ],
            'urls': [
                r'https?://[^\s]+',
                r'www\.[^\s]+',
            ],
            'email': [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            ],
            'headers': [
                r'^[\s\-=_]{10,}$',  # Lines of dashes/underscores
                r'^\*{10,}$',  # Lines of asterisks
            ]
        }
        
        # Common noise words to remove (optional)
        self.noise_words = {
            'en': ['page', 'continued', 'contd', 'ref', 'no', 'date'],
            'hi': ['पृष्ठ', 'जारी', 'संदर्भ', 'क्रमांक'],
            'mr': ['पृष्ठ', 'सुरू', 'संदर्भ', 'क्रमांक']
        }
    
    def clean(
        self,
        text: str,
        remove_urls: bool = True,
        remove_emails: bool = True,
        normalize_whitespace: bool = True,
        normalize_unicode: bool = True,
        remove_page_numbers: bool = True,
        language: str = 'en'
    ) -> CleanedText:
        """
        Clean text with various cleaning options.
        
        Args:
            text: Input text to clean
            remove_urls: Whether to remove URLs
            remove_emails: Whether to remove email addresses
            normalize_whitespace: Whether to normalize whitespace
            normalize_unicode: Whether to normalize Unicode characters
            remove_page_numbers: Whether to remove page numbers
            language: Language code for language-specific cleaning
            
        Returns:
            CleanedText with original and cleaned text
        """
        if not text:
            return CleanedText(
                original_text="",
                cleaned_text="",
                removed_patterns=[],
                char_count_before=0,
                char_count_after=0,
                cleaning_applied=[]
            )
        
        original_text = text
        char_count_before = len(text)
        removed_patterns = []
        cleaning_applied = []
        
        # Step 1: Unicode normalization
        if normalize_unicode:
            text = self._normalize_unicode(text)
            cleaning_applied.append('unicode_normalization')
        
        # Step 2: Remove URLs
        if remove_urls:
            text, urls_removed = self._remove_patterns(text, self.patterns_to_remove['urls'])
            if urls_removed:
                removed_patterns.extend(urls_removed)
                cleaning_applied.append('url_removal')
        
        # Step 3: Remove emails
        if remove_emails:
            text, emails_removed = self._remove_patterns(text, self.patterns_to_remove['email'])
            if emails_removed:
                removed_patterns.extend(emails_removed)
                cleaning_applied.append('email_removal')
        
        # Step 4: Remove page numbers
        if remove_page_numbers:
            text, pages_removed = self._remove_patterns(text, self.patterns_to_remove['page_numbers'])
            if pages_removed:
                removed_patterns.extend(pages_removed)
                cleaning_applied.append('page_number_removal')
        
        # Step 5: Remove headers/footers
        text = self._remove_header_footer_lines(text)
        cleaning_applied.append('header_footer_removal')
        
        # Step 6: Normalize whitespace
        if normalize_whitespace:
            text = self._normalize_whitespace(text)
            cleaning_applied.append('whitespace_normalization')
        
        # Step 7: Language-specific cleaning
        text = self._clean_language_specific(text, language)
        cleaning_applied.append(f'{language}_specific_cleaning')
        
        # Step 8: Remove extra newlines
        text = self._normalize_newlines(text)
        cleaning_applied.append('newline_normalization')
        
        char_count_after = len(text)
        
        logger.debug(
            f"Text cleaned: {char_count_before} → {char_count_after} chars "
            f"({len(cleaning_applied)} operations)"
        )
        
        return CleanedText(
            original_text=original_text,
            cleaned_text=text,
            removed_patterns=removed_patterns,
            char_count_before=char_count_before,
            char_count_after=char_count_after,
            cleaning_applied=cleaning_applied
        )
    
    def _normalize_unicode(self, text: str) -> str:
        """Normalize Unicode characters."""
        # Use NFKC normalization for compatibility
        # This converts things like ﬁ ligature to fi
        text = unicodedata.normalize('NFKC', text)
        return text
    
    def _remove_patterns(self, text: str, patterns: List[str]) -> tuple:
        """Remove text matching patterns."""
        removed = []
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)
            if matches:
                removed.extend(matches)
                text = re.sub(pattern, '', text, flags=re.MULTILINE | re.IGNORECASE)
        
        return text, removed
    
    def _remove_header_footer_lines(self, text: str) -> str:
        """Remove header and footer lines (lines of dashes, etc)."""
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line_stripped = line.strip()
            
            # Skip lines that are just separators
            if re.match(r'^[\s\-=_\*]{10,}$', line_stripped):
                continue
            
            # Skip very short lines (likely page numbers or artifacts)
            if len(line_stripped) < 3:
                continue
            
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _normalize_whitespace(self, text: str) -> str:
        """Normalize whitespace."""
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        
        # Replace tabs with spaces
        text = text.replace('\t', ' ')
        
        # Remove trailing whitespace from each line
        lines = [line.rstrip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        return text
    
    def _normalize_newlines(self, text: str) -> str:
        """Normalize newlines."""
        # Replace Windows line endings with Unix
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Replace 3+ consecutive newlines with 2
        while '\n\n\n' in text:
            text = text.replace('\n\n\n', '\n\n')
        
        return text.strip()
    
    def _clean_language_specific(self, text: str, language: str) -> str:
        """Apply language-specific cleaning."""
        
        if language in ['hi', 'mr']:
            # Devanagari-specific cleaning
            text = self._clean_devanagari(text)
        
        return text
    
    def _clean_devanagari(self, text: str) -> str:
        """Clean Devanagari text."""
        # Remove zero-width characters common in Devanagari
        text = text.replace('\u200b', '')  # Zero-width space
        text = text.replace('\u200c', '')  # Zero-width non-joiner
        text = text.replace('\u200d', '')  # Zero-width joiner
        
        # Normalize Devanagari nukta combinations
        # (Advanced: would need proper Unicode normalization)
        
        return text
    
    def clean_batch(
        self,
        texts: List[str],
        **kwargs
    ) -> List[CleanedText]:
        """
        Clean multiple texts in batch.
        
        Args:
            texts: List of texts to clean
            **kwargs: Arguments passed to clean()
            
        Returns:
            List of CleanedText objects
        """
        return [self.clean(text, **kwargs) for text in texts]
    
    def clean_pages(
        self,
        pages: List[Dict],
        **kwargs
    ) -> List[Dict]:
        """
        Clean text from page dictionaries.
        
        Args:
            pages: List of page dictionaries with 'text' key
            **kwargs: Arguments passed to clean()
            
        Returns:
            List of page dictionaries with cleaned text
        """
        cleaned_pages = []
        
        for page in pages:
            if 'text' in page and page['text']:
                cleaned = self.clean(page['text'], **kwargs)
                
                # Create new page dict with cleaned text
                cleaned_page = page.copy()
                cleaned_page['text'] = cleaned.cleaned_text
                cleaned_page['original_text'] = cleaned.original_text
                cleaned_page['char_count_before'] = cleaned.char_count_before
                cleaned_page['char_count_after'] = cleaned.char_count_after
                cleaned_page['cleaning_applied'] = cleaned.cleaning_applied
                
                cleaned_pages.append(cleaned_page)
            else:
                cleaned_pages.append(page)
        
        return cleaned_pages


def clean_text(text: str, language: str = 'en') -> str:
    """
    Convenience function to clean text.
    
    Args:
        text: Input text
        language: Language code
        
    Returns:
        Cleaned text string
    """
    cleaner = TextCleaner()
    result = cleaner.clean(text, language=language)
    return result.cleaned_text

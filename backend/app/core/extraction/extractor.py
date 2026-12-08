"""
BharatGov AI - Structured Information Extractor

Extract structured information from recruitment notices using LLM + Pydantic validation.
"""

import json
from typing import Optional, Dict, List
from loguru import logger

from app.models.schemas import RecruitmentExtraction
from app.core.extraction.llm_client import LLMClient
from app.utils.prompts import format_extraction_prompt, format_section_prompt


class RecruitmentExtractor:
    """
    Extract structured information from recruitment notifications.
    
    Uses LLM with Pydantic schema validation and retry logic.
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize extractor.
        
        Args:
            llm_client: Optional LLM client (will create if not provided)
        """
        self.llm_client = llm_client or LLMClient()
    
    def extract(
        self,
        document_text: str,
        document_id: str,
        sections: Optional[Dict[str, str]] = None,
        max_retries: int = 3
    ) -> Optional[RecruitmentExtraction]:
        """
        Extract structured information from document.
        
        Args:
            document_text: Full document text
            document_id: Document identifier
            sections: Optional dictionary of parsed sections
            max_retries: Number of retry attempts on validation failure
            
        Returns:
            RecruitmentExtraction object or None on failure
        """
        logger.info(f"Extracting structured data from document {document_id}")
        
        # Try section-based extraction first if sections available
        if sections:
            extracted_data = self._extract_from_sections(sections, document_id)
            if extracted_data:
                return extracted_data
        
        # Fallback to full document extraction
        extracted_data = self._extract_from_full_text(document_text, document_id, max_retries)
        
        return extracted_data
    
    def _extract_from_full_text(
        self,
        document_text: str,
        document_id: str,
        max_retries: int
    ) -> Optional[RecruitmentExtraction]:
        """Extract from full document text."""
        
        # Format prompt
        prompt = format_extraction_prompt(document_text)
        
        # Try extraction with retries
        for attempt in range(max_retries):
            try:
                logger.debug(f"Extraction attempt {attempt + 1}/{max_retries}")
                
                # Get LLM response
                response_json = self.llm_client.extract_json(
                    prompt=prompt,
                    temperature=0.1 + (attempt * 0.05),  # Increase temp slightly on retries
                    max_retries=2
                )
                
                if not response_json:
                    logger.warning(f"LLM returned no data on attempt {attempt + 1}")
                    continue
                
                # Add document_id
                response_json['document_id'] = document_id
                
                # Validate with Pydantic
                extraction = RecruitmentExtraction(**response_json)
                
                logger.info(
                    f"✅ Extraction successful on attempt {attempt + 1} "
                    f"(confidence: {extraction.confidence_score:.2f})"
                )
                
                return extraction
                
            except ValueError as e:
                # Pydantic validation error
                logger.warning(f"Validation failed on attempt {attempt + 1}: {e}")
                
                if attempt < max_retries - 1:
                    # Try to fix common issues and retry
                    continue
                else:
                    logger.error("All extraction attempts failed")
                    return None
            
            except Exception as e:
                logger.error(f"Extraction error on attempt {attempt + 1}: {e}")
                if attempt < max_retries - 1:
                    continue
                else:
                    return None
        
        return None
    
    def _extract_from_sections(
        self,
        sections: Dict[str, str],
        document_id: str
    ) -> Optional[RecruitmentExtraction]:
        """
        Extract using section-specific prompts.
        
        More accurate but requires good section parsing.
        """
        logger.info("Attempting section-based extraction")
        
        extracted_parts = {}
        
        # Extract from each section type
        section_extractors = {
            'eligibility': self._extract_eligibility,
            'qualification': self._extract_qualification,
            'age': self._extract_age_limit,
            'vacancy': self._extract_vacancy,
            'fee': self._extract_fee,
            'dates': self._extract_dates,
            'selection': self._extract_selection,
        }
        
        for section_type, extractor_func in section_extractors.items():
            if section_type in sections:
                section_text = sections[section_type]
                try:
                    result = extractor_func(section_text)
                    if result:
                        extracted_parts.update(result)
                except Exception as e:
                    logger.warning(f"Failed to extract {section_type}: {e}")
        
        # Try to build complete extraction
        if extracted_parts:
            try:
                # Add required fields
                extracted_parts['document_id'] = document_id
                
                # Provide defaults for missing required fields
                if 'posts' not in extracted_parts:
                    extracted_parts['posts'] = []
                if 'vacancies' not in extracted_parts:
                    extracted_parts['vacancies'] = {'total': 0}
                if 'qualification' not in extracted_parts:
                    extracted_parts['qualification'] = {
                        'degree_level': 'Not specified',
                        'required_degrees': []
                    }
                if 'age_limit' not in extracted_parts:
                    extracted_parts['age_limit'] = {
                        'minimum_age': None,
                        'maximum_age': None,
                        'relaxations': {}
                    }
                if 'important_dates' not in extracted_parts:
                    extracted_parts['important_dates'] = []
                if 'selection_process' not in extracted_parts:
                    extracted_parts['selection_process'] = {
                        'stages': []
                    }
                if 'confidence_score' not in extracted_parts:
                    extracted_parts['confidence_score'] = 0.7
                
                # Validate
                extraction = RecruitmentExtraction(**extracted_parts)
                logger.info("✅ Section-based extraction successful")
                return extraction
                
            except Exception as e:
                logger.warning(f"Section-based extraction validation failed: {e}")
                return None
        
        return None
    
    def _extract_eligibility(self, text: str) -> Dict:
        """Extract eligibility criteria."""
        # Placeholder - implement section-specific extraction
        return {}
    
    def _extract_qualification(self, text: str) -> Dict:
        """Extract qualification requirements."""
        # Placeholder
        return {}
    
    def _extract_age_limit(self, text: str) -> Dict:
        """Extract age limit and relaxations."""
        # Placeholder
        return {}
    
    def _extract_vacancy(self, text: str) -> Dict:
        """Extract vacancy details."""
        # Placeholder
        return {}
    
    def _extract_fee(self, text: str) -> Dict:
        """Extract fee structure."""
        # Placeholder
        return {}
    
    def _extract_dates(self, text: str) -> Dict:
        """Extract important dates."""
        # Placeholder
        return {}
    
    def _extract_selection(self, text: str) -> Dict:
        """Extract selection process."""
        # Placeholder
        return {}


def extract_recruitment_data(
    document_text: str,
    document_id: str,
    sections: Optional[Dict[str, str]] = None
) -> Optional[RecruitmentExtraction]:
    """
    Convenience function to extract recruitment data.
    
    Args:
        document_text: Document text
        document_id: Document ID
        sections: Optional parsed sections
        
    Returns:
        RecruitmentExtraction or None
    """
    extractor = RecruitmentExtractor()
    return extractor.extract(document_text, document_id, sections)

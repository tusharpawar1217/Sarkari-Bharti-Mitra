"""
BharatGov AI - Extraction Module

Structured information extraction from recruitment notices.
"""

from app.core.extraction.llm_client import LLMClient, get_llm_client
from app.core.extraction.extractor import RecruitmentExtractor, extract_recruitment_data

__all__ = [
    'LLMClient',
    'get_llm_client',
    'RecruitmentExtractor',
    'extract_recruitment_data',
]

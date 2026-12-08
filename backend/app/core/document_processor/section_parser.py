"""
BharatGov AI - Section Parser

Identify and parse sections in recruitment notification documents.
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from loguru import logger


@dataclass
class Section:
    """Document section."""
    title: str
    content: str
    start_line: int
    end_line: int
    section_type: str  # eligibility, qualification, age, fee, dates, etc.
    confidence: float
    page_numbers: List[int]


class SectionParser:
    """
    Parse recruitment notifications into logical sections.
    
    Identifies:
    - Eligibility criteria
    - Qualification requirements
    - Age limits
    - Application fees
    - Important dates
    - Selection process
    - How to apply
    - Vacancy details
    """
    
    def __init__(self):
        # Section header patterns (English)
        self.section_patterns_en = {
            'eligibility': [
                r'eligibility\s+criteria',
                r'eligibility\s+conditions',
                r'who\s+can\s+apply',
                r'eligible\s+candidates',
            ],
            'qualification': [
                r'educational\s+qualification',
                r'qualification\s+required',
                r'academic\s+qualification',
                r'minimum\s+qualification',
            ],
            'age': [
                r'age\s+limit',
                r'age\s+as\s+on',
                r'age\s+criteria',
                r'age\s+relaxation',
            ],
            'fee': [
                r'application\s+fee',
                r'examination\s+fee',
                r'fee\s+details',
                r'fee\s+structure',
            ],
            'dates': [
                r'important\s+dates',
                r'key\s+dates',
                r'last\s+date',
                r'opening\s+date',
                r'closing\s+date',
            ],
            'selection': [
                r'selection\s+process',
                r'selection\s+procedure',
                r'mode\s+of\s+selection',
                r'examination\s+pattern',
            ],
            'vacancy': [
                r'vacancy\s+details',
                r'number\s+of\s+posts',
                r'post\s+wise\s+vacancy',
                r'total\s+vacancies',
            ],
            'how_to_apply': [
                r'how\s+to\s+apply',
                r'application\s+procedure',
                r'mode\s+of\s+application',
                r'online\s+application',
            ],
            'documents': [
                r'documents\s+required',
                r'required\s+documents',
                r'document\s+verification',
                r'certificates\s+required',
            ]
        }
        
        # Section header patterns (Hindi)
        self.section_patterns_hi = {
            'eligibility': [
                r'पात्रता\s+मानदंड',
                r'पात्रता\s+शर्तें',
            ],
            'qualification': [
                r'शैक्षणिक\s+योग्यता',
                r'न्यूनतम\s+योग्यता',
            ],
            'age': [
                r'आयु\s+सीमा',
                r'आयु\s+में\s+छूट',
            ],
            'fee': [
                r'आवेदन\s+शुल्क',
                r'परीक्षा\s+शुल्क',
            ],
            'dates': [
                r'महत्वपूर्ण\s+तिथियां',
                r'अंतिम\s+तिथि',
            ],
        }
        
        # Section header patterns (Marathi)
        self.section_patterns_mr = {
            'eligibility': [
                r'पात्रता\s+निकष',
                r'पात्रता\s+अटी',
            ],
            'qualification': [
                r'शैक्षणिक\s+पात्रता',
                r'किमान\s+पात्रता',
            ],
            'age': [
                r'वयोमर्यादा',
                r'वयात\s+सवलत',
            ],
            'fee': [
                r'अर्ज\s+फी',
                r'परीक्षा\s+फी',
            ],
            'dates': [
                r'महत्त्वाच्या\s+तारखा',
                r'शेवटची\s+तारीख',
            ],
        }
        
        # Combine all patterns
        self.all_patterns = {}
        for lang_patterns in [self.section_patterns_en, self.section_patterns_hi, self.section_patterns_mr]:
            for section_type, patterns in lang_patterns.items():
                if section_type not in self.all_patterns:
                    self.all_patterns[section_type] = []
                self.all_patterns[section_type].extend(patterns)
    
    def parse_sections(self, text: str, pages: Optional[List[Dict]] = None) -> List[Section]:
        """
        Parse document into sections.
        
        Args:
            text: Full document text
            pages: Optional list of page dictionaries for page number tracking
            
        Returns:
            List of identified sections
        """
        logger.info("Parsing document sections...")
        
        lines = text.split('\n')
        sections = []
        
        # Find section headers
        section_boundaries = self._find_section_boundaries(lines)
        
        # Create sections
        for i, (start_line, header, section_type) in enumerate(section_boundaries):
            # Determine end line (start of next section or end of document)
            if i < len(section_boundaries) - 1:
                end_line = section_boundaries[i + 1][0]
            else:
                end_line = len(lines)
            
            # Extract content
            content_lines = lines[start_line + 1:end_line]
            content = '\n'.join(content_lines).strip()
            
            # Determine page numbers if page info available
            page_numbers = []
            if pages:
                page_numbers = self._get_page_numbers_for_lines(start_line, end_line, pages)
            
            # Calculate confidence (simple heuristic)
            confidence = 0.8 if len(content) > 50 else 0.5
            
            section = Section(
                title=header.strip(),
                content=content,
                start_line=start_line,
                end_line=end_line,
                section_type=section_type,
                confidence=confidence,
                page_numbers=page_numbers
            )
            
            sections.append(section)
        
        logger.info(f"Found {len(sections)} sections")
        
        return sections
    
    def _find_section_boundaries(self, lines: List[str]) -> List[Tuple[int, str, str]]:
        """
        Find section boundaries in text.
        
        Returns:
            List of (line_number, header_text, section_type) tuples
        """
        boundaries = []
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            
            if not line_lower or len(line_lower) < 5:
                continue
            
            # Check if line matches any section pattern
            for section_type, patterns in self.all_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, line, re.IGNORECASE):
                        boundaries.append((i, line, section_type))
                        break
                
                if boundaries and boundaries[-1][0] == i:
                    break  # Found match for this line
        
        return boundaries
    
    def _get_page_numbers_for_lines(
        self,
        start_line: int,
        end_line: int,
        pages: List[Dict]
    ) -> List[int]:
        """Get page numbers that contain the given line range."""
        page_numbers = set()
        
        current_line = 0
        for page in pages:
            page_text = page.get('text', '')
            page_line_count = len(page_text.split('\n'))
            
            # Check if this page overlaps with our line range
            if current_line <= start_line < current_line + page_line_count or \
               current_line <= end_line < current_line + page_line_count:
                page_numbers.add(page.get('page_number', 0))
            
            current_line += page_line_count
        
        return sorted(list(page_numbers))
    
    def get_section_by_type(self, sections: List[Section], section_type: str) -> Optional[Section]:
        """
        Get first section of given type.
        
        Args:
            sections: List of sections
            section_type: Type to find (eligibility, qualification, etc.)
            
        Returns:
            First matching section or None
        """
        for section in sections:
            if section.section_type == section_type:
                return section
        return None
    
    def get_sections_by_type(self, sections: List[Section], section_type: str) -> List[Section]:
        """Get all sections of given type."""
        return [s for s in sections if s.section_type == section_type]
    
    def sections_to_dict(self, sections: List[Section]) -> Dict[str, str]:
        """
        Convert sections to dictionary format.
        
        Returns:
            Dictionary mapping section types to content
        """
        result = {}
        
        for section in sections:
            # If multiple sections of same type, concatenate
            if section.section_type in result:
                result[section.section_type] += '\n\n' + section.content
            else:
                result[section.section_type] = section.content
        
        return result


def parse_document_sections(text: str, pages: Optional[List[Dict]] = None) -> List[Section]:
    """
    Convenience function to parse sections.
    
    Args:
        text: Document text
        pages: Optional page information
        
    Returns:
        List of parsed sections
    """
    parser = SectionParser()
    return parser.parse_sections(text, pages)

"""
BharatGov AI - Table Parser

Extract tables from PDF documents using pdfplumber.
Particularly useful for vacancy breakdowns and category-wise information.
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

import pdfplumber
from loguru import logger


@dataclass
class TableData:
    """Extracted table data."""
    page_number: int
    table_index: int
    headers: List[str]
    rows: List[List[str]]
    row_count: int
    column_count: int
    bbox: Tuple[float, float, float, float]  # x0, y0, x1, y1
    
    def to_dict(self) -> Dict:
        """Convert to dictionary format."""
        return {
            'page_number': self.page_number,
            'table_index': self.table_index,
            'headers': self.headers,
            'rows': self.rows,
            'row_count': self.row_count,
            'column_count': self.column_count,
            'bbox': self.bbox
        }
    
    def to_text(self) -> str:
        """Convert table to readable text format."""
        lines = []
        
        # Add headers
        if self.headers:
            lines.append(' | '.join(self.headers))
            lines.append('-' * (len(' | '.join(self.headers))))
        
        # Add rows
        for row in self.rows:
            lines.append(' | '.join(str(cell) for cell in row))
        
        return '\n'.join(lines)


class TableParser:
    """
    Extract and parse tables from PDF documents.
    
    Uses pdfplumber for accurate table detection and extraction.
    """
    
    def __init__(self):
        self.table_settings = {
            "vertical_strategy": "lines",
            "horizontal_strategy": "lines",
            "explicit_vertical_lines": [],
            "explicit_horizontal_lines": [],
            "snap_tolerance": 3,
            "join_tolerance": 3,
            "edge_min_length": 3,
            "min_words_vertical": 3,
            "min_words_horizontal": 1,
        }
    
    def extract_tables_from_pdf(self, pdf_path: str) -> List[TableData]:
        """
        Extract all tables from a PDF document.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of TableData objects
        """
        logger.info(f"Extracting tables from {pdf_path}")
        
        all_tables = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = self._extract_page_tables(page, page_num + 1)
                    all_tables.extend(page_tables)
            
            logger.info(f"Extracted {len(all_tables)} tables from {pdf_path}")
            return all_tables
            
        except Exception as e:
            logger.error(f"Error extracting tables: {e}")
            return []
    
    def _extract_page_tables(
        self,
        page: pdfplumber.pdf.Page,
        page_number: int
    ) -> List[TableData]:
        """Extract tables from a single page."""
        tables = []
        
        try:
            # Find tables using pdfplumber
            found_tables = page.find_tables(table_settings=self.table_settings)
            
            if not found_tables:
                logger.debug(f"No tables found on page {page_number}")
                return tables
            
            logger.debug(f"Found {len(found_tables)} tables on page {page_number}")
            
            for table_idx, table in enumerate(found_tables):
                try:
                    # Extract table data
                    extracted = table.extract()
                    
                    if not extracted or len(extracted) == 0:
                        continue
                    
                    # Separate headers and rows
                    headers = extracted[0] if extracted else []
                    rows = extracted[1:] if len(extracted) > 1 else []
                    
                    # Clean headers and rows
                    headers = [self._clean_cell(h) for h in headers]
                    rows = [[self._clean_cell(cell) for cell in row] for row in rows]
                    
                    # Get table bounding box
                    bbox = table.bbox
                    
                    table_data = TableData(
                        page_number=page_number,
                        table_index=table_idx,
                        headers=headers,
                        rows=rows,
                        row_count=len(rows),
                        column_count=len(headers),
                        bbox=bbox
                    )
                    
                    tables.append(table_data)
                    
                    logger.debug(
                        f"Extracted table {table_idx} from page {page_number}: "
                        f"{table_data.row_count} rows, {table_data.column_count} columns"
                    )
                    
                except Exception as e:
                    logger.warning(f"Failed to extract table {table_idx} on page {page_number}: {e}")
                    continue
            
            return tables
            
        except Exception as e:
            logger.error(f"Error processing tables on page {page_number}: {e}")
            return []
    
    def _clean_cell(self, cell: Optional[str]) -> str:
        """Clean table cell content."""
        if cell is None:
            return ""
        
        # Convert to string and strip whitespace
        cell_str = str(cell).strip()
        
        # Remove multiple spaces
        cell_str = ' '.join(cell_str.split())
        
        return cell_str
    
    def find_vacancy_table(self, tables: List[TableData]) -> Optional[TableData]:
        """
        Find the table containing vacancy information.
        
        Looks for tables with headers like:
        - Post, Category, Vacancies
        - SC, ST, OBC, General
        - Posts, UR, OBC, SC, ST, EWS
        """
        vacancy_keywords = [
            'vacancy', 'vacancies', 'post', 'posts', 'category', 'categories',
            'sc', 'st', 'obc', 'general', 'ews', 'ur', 'unreserved'
        ]
        
        for table in tables:
            # Check if headers contain vacancy-related keywords
            headers_lower = [h.lower() for h in table.headers]
            
            # Count matching keywords
            matches = sum(
                1 for keyword in vacancy_keywords
                if any(keyword in h for h in headers_lower)
            )
            
            # If we have multiple matching keywords, likely a vacancy table
            if matches >= 2:
                logger.info(f"Found vacancy table on page {table.page_number}, table {table.table_index}")
                return table
        
        return None
    
    def parse_vacancy_table(self, table: TableData) -> Dict[str, int]:
        """
        Parse vacancy table into category-wise counts.
        
        Returns dictionary like:
        {
            'total': 50,
            'general': 20,
            'sc': 10,
            'st': 5,
            'obc': 10,
            'ews': 5
        }
        """
        vacancies = {}
        
        # Try to identify category columns
        category_map = {
            'general': ['general', 'gen', 'ur', 'unreserved'],
            'sc': ['sc', 'scheduled caste'],
            'st': ['st', 'scheduled tribe'],
            'obc': ['obc', 'other backward class', 'obc-ncl'],
            'ews': ['ews', 'economically weaker section'],
            'total': ['total', 'total vacancies']
        }
        
        # Map header indices to categories
        header_to_category = {}
        for idx, header in enumerate(table.headers):
            header_lower = header.lower()
            for category, keywords in category_map.items():
                if any(keyword in header_lower for keyword in keywords):
                    header_to_category[idx] = category
                    break
        
        # Extract numbers from rows
        for row in table.rows:
            for idx, cell in enumerate(row):
                if idx in header_to_category:
                    category = header_to_category[idx]
                    try:
                        # Extract numeric value
                        number = self._extract_number(cell)
                        if number is not None:
                            vacancies[category] = vacancies.get(category, 0) + number
                    except:
                        continue
        
        logger.debug(f"Parsed vacancy counts: {vacancies}")
        return vacancies
    
    def _extract_number(self, text: str) -> Optional[int]:
        """Extract integer from text."""
        import re
        
        if not text:
            return None
        
        # Remove common non-numeric characters
        text_clean = text.replace(',', '').replace('-', '').strip()
        
        # Find first number in text
        match = re.search(r'\d+', text_clean)
        if match:
            return int(match.group())
        
        return None


def extract_tables(pdf_path: str) -> List[TableData]:
    """
    Convenience function to extract tables from PDF.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        List of extracted tables
    """
    parser = TableParser()
    return parser.extract_tables_from_pdf(pdf_path)

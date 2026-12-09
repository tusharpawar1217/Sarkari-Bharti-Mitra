"""
BharatGov AI - Web Scraper

Scrapes government job portals for new recruitment notifications.
"""

from typing import List, Dict, Optional, Any
from datetime import datetime, date
from pydantic import BaseModel, HttpUrl, Field
import re
from loguru import logger

from .sources import SourceConfig, SourceRegistry


class ScrapedNotification(BaseModel):
    """
    A scraped recruitment notification.
    """
    # Identification
    notification_id: Optional[str] = Field(None, description="Unique ID if available")
    source_id: str = Field(..., description="Source from which scraped")
    
    # Basic information
    title: str = Field(..., description="Notification title")
    organization: Optional[str] = Field(None, description="Recruiting organization")
    post_name: Optional[str] = Field(None, description="Post/position name")
    
    # Links
    notification_url: str = Field(..., description="URL to notification page")
    pdf_url: Optional[str] = Field(None, description="Direct PDF link if available")
    
    # Dates
    published_date: Optional[date] = Field(None, description="Date published")
    application_start_date: Optional[date] = Field(None)
    application_end_date: Optional[date] = Field(None)
    exam_date: Optional[date] = Field(None)
    
    # Details
    total_vacancies: Optional[int] = Field(None, ge=0)
    age_min: Optional[int] = Field(None, ge=18)
    age_max: Optional[int] = Field(None, le=100)
    
    # Metadata
    tags: List[str] = Field(default_factory=list)
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Raw data
    raw_text: Optional[str] = Field(None, description="Raw notification text")
    
    class Config:
        json_encoders = {
            date: lambda v: v.isoformat() if v else None,
            datetime: lambda v: v.isoformat() if v else None
        }
    
    def is_active(self) -> bool:
        """Check if notification is currently active."""
        if not self.application_end_date:
            return True  # Unknown, assume active
        return self.application_end_date >= date.today()
    
    def days_remaining(self) -> Optional[int]:
        """Get days remaining for application."""
        if not self.application_end_date:
            return None
        delta = self.application_end_date - date.today()
        return max(0, delta.days)


class RecruitmentScraper:
    """
    Web scraper for government recruitment portals.
    
    Note: This is a template/mock implementation. Real scraping requires
    BeautifulSoup4/Selenium and handling of dynamic content, CAPTCHAs, etc.
    """
    
    def __init__(self):
        """Initialize scraper."""
        self.sources = SourceRegistry.get_all_sources()
        logger.info(f"RecruitmentScraper initialized with {len(self.sources)} sources")
    
    def scrape_source(self, source_id: str) -> List[ScrapedNotification]:
        """
        Scrape notifications from a specific source.
        
        Args:
            source_id: Source identifier
        
        Returns:
            List of scraped notifications
        
        Note: This is a mock implementation. Real implementation would use
        requests + BeautifulSoup or Selenium for dynamic content.
        """
        source = SourceRegistry.get_source_by_id(source_id)
        if not source:
            logger.error(f"Source not found: {source_id}")
            return []
        
        if not source.enabled:
            logger.info(f"Source disabled: {source_id}")
            return []
        
        logger.info(f"Scraping source: {source.name}")
        
        try:
            # Mock implementation - would use real HTTP requests and parsing
            notifications = self._mock_scrape(source)
            logger.info(f"Scraped {len(notifications)} notifications from {source.name}")
            return notifications
        
        except Exception as e:
            logger.error(f"Error scraping {source.name}: {str(e)}")
            return []
    
    def scrape_all_sources(self, enabled_only: bool = True) -> Dict[str, List[ScrapedNotification]]:
        """
        Scrape all configured sources.
        
        Args:
            enabled_only: Only scrape enabled sources
        
        Returns:
            Dict mapping source_id to list of notifications
        """
        sources = SourceRegistry.get_enabled_sources() if enabled_only else self.sources
        
        results = {}
        for source in sources:
            notifications = self.scrape_source(source.source_id)
            results[source.source_id] = notifications
        
        total_notifications = sum(len(notifs) for notifs in results.values())
        logger.info(f"Scraped {total_notifications} total notifications from {len(sources)} sources")
        
        return results
    
    def scrape_high_priority(self, min_priority: int = 8) -> Dict[str, List[ScrapedNotification]]:
        """
        Scrape only high priority sources.
        
        Args:
            min_priority: Minimum priority level
        
        Returns:
            Dict mapping source_id to list of notifications
        """
        sources = SourceRegistry.get_high_priority_sources(min_priority)
        
        results = {}
        for source in sources:
            notifications = self.scrape_source(source.source_id)
            results[source.source_id] = notifications
        
        return results
    
    def _mock_scrape(self, source: SourceConfig) -> List[ScrapedNotification]:
        """
        Mock scraping implementation.
        
        In production, this would:
        1. Make HTTP request to source.notification_list_url
        2. Parse HTML with BeautifulSoup
        3. Extract notification data using selectors
        4. Follow links to get detailed information
        5. Download and parse PDFs if needed
        """
        # Mock data for demonstration
        mock_notifications = {
            "upsc": [
                ScrapedNotification(
                    source_id="upsc",
                    title="UPSC Civil Services Examination 2024",
                    organization="Union Public Service Commission",
                    post_name="Civil Services (IAS/IPS/IFS)",
                    notification_url="https://www.upsc.gov.in/recruitment/civil-services-2024",
                    published_date=date(2024, 2, 15),
                    application_start_date=date(2024, 2, 15),
                    application_end_date=date(2024, 3, 20),
                    exam_date=date(2024, 6, 2),
                    total_vacancies=1000,
                    age_min=21,
                    age_max=32,
                    tags=["upsc", "civil_services", "ias", "ips"]
                ),
                ScrapedNotification(
                    source_id="upsc",
                    title="UPSC Engineering Services Examination 2024",
                    organization="Union Public Service Commission",
                    post_name="Engineering Services",
                    notification_url="https://www.upsc.gov.in/recruitment/ese-2024",
                    published_date=date(2024, 1, 10),
                    application_start_date=date(2024, 1, 10),
                    application_end_date=date(2024, 2, 10),
                    exam_date=date(2024, 5, 15),
                    total_vacancies=300,
                    age_min=21,
                    age_max=30,
                    tags=["upsc", "engineering", "ese"]
                )
            ],
            "ssc": [
                ScrapedNotification(
                    source_id="ssc",
                    title="SSC CGL 2024 - Combined Graduate Level Examination",
                    organization="Staff Selection Commission",
                    post_name="Various Group B & C Posts",
                    notification_url="https://ssc.nic.in/cgl-2024",
                    published_date=date(2024, 3, 1),
                    application_start_date=date(2024, 3, 1),
                    application_end_date=date(2024, 3, 25),
                    total_vacancies=5000,
                    age_min=18,
                    age_max=27,
                    tags=["ssc", "cgl", "graduate"]
                ),
                ScrapedNotification(
                    source_id="ssc",
                    title="SSC CHSL 2024 - Combined Higher Secondary Level",
                    organization="Staff Selection Commission",
                    post_name="LDC, DEO, PA, SA",
                    notification_url="https://ssc.nic.in/chsl-2024",
                    published_date=date(2024, 2, 20),
                    application_start_date=date(2024, 2, 20),
                    application_end_date=date(2024, 3, 15),
                    total_vacancies=3500,
                    age_min=18,
                    age_max=27,
                    tags=["ssc", "chsl", "12th_pass"]
                )
            ],
            "mpsc_maharashtra": [
                ScrapedNotification(
                    source_id="mpsc_maharashtra",
                    title="MPSC State Service Preliminary Exam 2024",
                    organization="Maharashtra Public Service Commission",
                    post_name="State Services",
                    notification_url="https://mpsc.gov.in/state-services-2024",
                    published_date=date(2024, 1, 15),
                    application_start_date=date(2024, 1, 15),
                    application_end_date=date(2024, 2, 20),
                    exam_date=date(2024, 5, 10),
                    total_vacancies=250,
                    age_min=19,
                    age_max=38,
                    tags=["mpsc", "maharashtra", "state_services"]
                )
            ],
            "railway_rrb": [
                ScrapedNotification(
                    source_id="railway_rrb",
                    title="RRB NTPC 2024 - Non-Technical Popular Categories",
                    organization="Railway Recruitment Board",
                    post_name="NTPC (Graduate Posts)",
                    notification_url="https://rrbcdg.gov.in/ntpc-2024",
                    published_date=date(2024, 2, 1),
                    application_start_date=date(2024, 2, 1),
                    application_end_date=date(2024, 3, 10),
                    total_vacancies=8000,
                    age_min=18,
                    age_max=33,
                    tags=["railway", "rrb", "ntpc", "graduate"]
                )
            ]
        }
        
        return mock_notifications.get(source.source_id, [])
    
    def extract_from_text(self, text: str, source_id: str) -> Optional[ScrapedNotification]:
        """
        Extract notification details from raw text using regex/NLP.
        
        This is a simplified version. Production would use:
        - LLM-based extraction (already implemented in Phase 1)
        - Regex patterns for common formats
        - NLP for entity extraction
        """
        # Basic patterns
        vacancy_pattern = r"(\d+)\s*(?:vacancies|posts|positions)"
        age_pattern = r"age.*?(\d+).*?(?:to|-).*?(\d+)"
        
        vacancies_match = re.search(vacancy_pattern, text, re.IGNORECASE)
        age_match = re.search(age_pattern, text, re.IGNORECASE)
        
        total_vacancies = int(vacancies_match.group(1)) if vacancies_match else None
        age_min = int(age_match.group(1)) if age_match else None
        age_max = int(age_match.group(2)) if age_match else None
        
        return ScrapedNotification(
            source_id=source_id,
            title="Extracted Notification",
            notification_url="",
            total_vacancies=total_vacancies,
            age_min=age_min,
            age_max=age_max,
            raw_text=text
        )
    
    def filter_by_date_range(
        self,
        notifications: List[ScrapedNotification],
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[ScrapedNotification]:
        """Filter notifications by application date range."""
        filtered = []
        
        for notif in notifications:
            if start_date and notif.application_end_date and notif.application_end_date < start_date:
                continue
            if end_date and notif.application_start_date and notif.application_start_date > end_date:
                continue
            filtered.append(notif)
        
        return filtered
    
    def filter_active_only(self, notifications: List[ScrapedNotification]) -> List[ScrapedNotification]:
        """Filter to get only active notifications."""
        return [n for n in notifications if n.is_active()]
    
    def sort_by_deadline(self, notifications: List[ScrapedNotification], ascending: bool = True) -> List[ScrapedNotification]:
        """Sort notifications by application deadline."""
        return sorted(
            notifications,
            key=lambda n: n.application_end_date if n.application_end_date else date.max,
            reverse=not ascending
        )


logger.info("RecruitmentScraper module loaded")

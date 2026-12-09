"""
BharatGov AI - Recruitment Source Registry

Configuration for government job portals and notification sources.
"""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, HttpUrl, Field
from enum import Enum
from loguru import logger


class SourceType(str, Enum):
    """Types of recruitment sources."""
    GOVERNMENT_PORTAL = "government_portal"
    STATE_PORTAL = "state_portal"
    RAILWAY = "railway"
    BANKING = "banking"
    PSU = "psu"
    DEFENSE = "defense"
    RSS_FEED = "rss_feed"


class SourceConfig(BaseModel):
    """
    Configuration for a recruitment source.
    """
    source_id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Human-readable name")
    source_type: SourceType
    base_url: str = Field(..., description="Base URL of the portal")
    
    # Scraping configuration
    enabled: bool = Field(True, description="Enable/disable scraping")
    scrape_interval_hours: int = Field(24, ge=1, description="Scraping frequency in hours")
    
    # Selectors for scraping (CSS or XPath)
    notification_list_url: Optional[str] = None
    notification_selector: Optional[str] = Field(None, description="CSS selector for notification items")
    title_selector: Optional[str] = None
    date_selector: Optional[str] = None
    link_selector: Optional[str] = None
    
    # Metadata
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    priority: int = Field(5, ge=1, le=10, description="Priority (1=lowest, 10=highest)")
    
    class Config:
        use_enum_values = True


class SourceRegistry:
    """
    Central registry of recruitment notification sources.
    
    Contains configurations for major Indian government job portals.
    """
    
    @staticmethod
    def get_all_sources() -> List[SourceConfig]:
        """Get all configured sources."""
        return [
            # Central Government Portals
            SourceConfig(
                source_id="upsc",
                name="Union Public Service Commission (UPSC)",
                source_type=SourceType.GOVERNMENT_PORTAL,
                base_url="https://www.upsc.gov.in",
                notification_list_url="https://www.upsc.gov.in/recruitment",
                tags=["central", "civil_services", "upsc"],
                priority=10
            ),
            SourceConfig(
                source_id="ssc",
                name="Staff Selection Commission (SSC)",
                source_type=SourceType.GOVERNMENT_PORTAL,
                base_url="https://ssc.nic.in",
                notification_list_url="https://ssc.nic.in/",
                tags=["central", "ssc", "group_b", "group_c"],
                priority=10
            ),
            SourceConfig(
                source_id="railway_rrb",
                name="Railway Recruitment Board (RRB)",
                source_type=SourceType.RAILWAY,
                base_url="https://rrbcdg.gov.in",
                notification_list_url="https://rrbcdg.gov.in/",
                tags=["railway", "central", "technical"],
                priority=9
            ),
            SourceConfig(
                source_id="ibps",
                name="Institute of Banking Personnel Selection (IBPS)",
                source_type=SourceType.BANKING,
                base_url="https://www.ibps.in",
                notification_list_url="https://www.ibps.in/",
                tags=["banking", "ibps", "clerk", "po"],
                priority=9
            ),
            
            # State Government Portals
            SourceConfig(
                source_id="mpsc_maharashtra",
                name="Maharashtra Public Service Commission (MPSC)",
                source_type=SourceType.STATE_PORTAL,
                base_url="https://mpsc.gov.in",
                notification_list_url="https://mpsc.gov.in/",
                tags=["maharashtra", "state", "mpsc"],
                priority=8
            ),
            SourceConfig(
                source_id="maha_rojgar",
                name="Maha Rojgar (Maharashtra Employment)",
                source_type=SourceType.STATE_PORTAL,
                base_url="https://mahapariksha.gov.in",
                notification_list_url="https://mahapariksha.gov.in/",
                tags=["maharashtra", "state", "recruitment"],
                priority=7
            ),
            
            # Defense
            SourceConfig(
                source_id="indian_army",
                name="Indian Army Recruitment",
                source_type=SourceType.DEFENSE,
                base_url="https://www.joinindianarmy.nic.in",
                notification_list_url="https://www.joinindianarmy.nic.in/",
                tags=["defense", "army", "soldier"],
                priority=8
            ),
            SourceConfig(
                source_id="indian_navy",
                name="Indian Navy Recruitment",
                source_type=SourceType.DEFENSE,
                base_url="https://www.joinindiannavy.gov.in",
                notification_list_url="https://www.joinindiannavy.gov.in/",
                tags=["defense", "navy", "sailor"],
                priority=8
            ),
            
            # PSU
            SourceConfig(
                source_id="ongc",
                name="ONGC Recruitment",
                source_type=SourceType.PSU,
                base_url="https://www.ongcindia.com",
                notification_list_url="https://www.ongcindia.com/wps/wcm/connect/en/careers/",
                tags=["psu", "oil", "engineering"],
                priority=7
            ),
            SourceConfig(
                source_id="ntpc",
                name="NTPC Recruitment",
                source_type=SourceType.PSU,
                base_url="https://www.ntpc.co.in",
                notification_list_url="https://www.ntpc.co.in/en/careers",
                tags=["psu", "power", "engineering"],
                priority=7
            )
        ]
    
    @staticmethod
    def get_source_by_id(source_id: str) -> Optional[SourceConfig]:
        """Get source configuration by ID."""
        sources = SourceRegistry.get_all_sources()
        return next((s for s in sources if s.source_id == source_id), None)
    
    @staticmethod
    def get_sources_by_type(source_type: SourceType) -> List[SourceConfig]:
        """Get all sources of a specific type."""
        sources = SourceRegistry.get_all_sources()
        return [s for s in sources if s.source_type == source_type]
    
    @staticmethod
    def get_sources_by_tag(tag: str) -> List[SourceConfig]:
        """Get all sources with a specific tag."""
        sources = SourceRegistry.get_all_sources()
        return [s for s in sources if tag.lower() in [t.lower() for t in s.tags]]
    
    @staticmethod
    def get_enabled_sources() -> List[SourceConfig]:
        """Get all enabled sources."""
        sources = SourceRegistry.get_all_sources()
        return [s for s in sources if s.enabled]
    
    @staticmethod
    def get_high_priority_sources(min_priority: int = 8) -> List[SourceConfig]:
        """Get high priority sources."""
        sources = SourceRegistry.get_all_sources()
        return [s for s in sources if s.priority >= min_priority]


logger.info(f"SourceRegistry loaded with {len(SourceRegistry.get_all_sources())} sources")

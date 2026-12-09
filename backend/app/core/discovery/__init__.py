"""
BharatGov AI - Recruitment Discovery Module

Web scraping, notification monitoring, and auto-eligibility checking.
"""

from .scraper import RecruitmentScraper, ScrapedNotification
from .monitor import NotificationMonitor, MonitorConfig
from .sources import SourceRegistry, SourceConfig

__all__ = [
    "RecruitmentScraper",
    "ScrapedNotification",
    "NotificationMonitor",
    "MonitorConfig",
    "SourceRegistry",
    "SourceConfig"
]

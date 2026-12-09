"""
BharatGov AI - Notification Monitor

Monitors recruitment sources and auto-checks eligibility for candidates.
"""

from typing import List, Dict, Optional, Any, Callable
from datetime import datetime, date, timedelta
from pydantic import BaseModel, Field
from loguru import logger

from .scraper import RecruitmentScraper, ScrapedNotification
from .sources import SourceRegistry, SourceConfig
from app.core.eligibility import (
    CandidateProfile,
    EligibilityChecker,
    EligibilityRules,
    EligibilityResult,
    AgeRule,
    QualificationRule,
    Category
)


class MonitorConfig(BaseModel):
    """Configuration for notification monitoring."""
    # Monitoring settings
    enabled: bool = Field(True, description="Enable monitoring")
    check_interval_hours: int = Field(24, ge=1, description="Check frequency in hours")
    
    # Source filtering
    source_ids: Optional[List[str]] = Field(None, description="Specific sources to monitor (None = all)")
    min_priority: int = Field(8, ge=1, le=10, description="Minimum source priority")
    
    # Notification filtering
    active_only: bool = Field(True, description="Only monitor active notifications")
    days_ahead: int = Field(90, ge=1, description="Look ahead this many days")
    
    # Auto-eligibility checking
    auto_check_eligibility: bool = Field(True, description="Automatically check eligibility")
    notify_on_eligible: bool = Field(True, description="Send notifications for eligible jobs")


class DiscoveredJob(BaseModel):
    """
    A discovered job with eligibility status.
    """
    notification: ScrapedNotification
    eligible: Optional[bool] = None
    eligibility_result: Optional[Dict[str, Any]] = None
    matched_profile: Optional[str] = Field(None, description="Name of matched candidate profile")
    discovered_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        arbitrary_types_allowed = True


class NotificationMonitor:
    """
    Monitors recruitment sources and auto-checks eligibility.
    
    Features:
    - Periodic scraping of configured sources
    - Duplicate detection
    - Auto-eligibility checking against candidate profiles
    - Notification alerts for eligible jobs
    """
    
    def __init__(self, config: Optional[MonitorConfig] = None):
        """
        Initialize monitor.
        
        Args:
            config: Monitor configuration (uses defaults if None)
        """
        self.config = config or MonitorConfig()
        self.scraper = RecruitmentScraper()
        self.eligibility_checker = EligibilityChecker()
        
        # Storage (in production, use database)
        self.discovered_jobs: List[DiscoveredJob] = []
        self.candidate_profiles: Dict[str, CandidateProfile] = {}
        self.last_check: Optional[datetime] = None
        
        logger.info(f"NotificationMonitor initialized (interval: {self.config.check_interval_hours}h)")
    
    def add_candidate_profile(self, profile: CandidateProfile):
        """Add a candidate profile to monitor for."""
        self.candidate_profiles[profile.name] = profile
        logger.info(f"Added candidate profile for monitoring: {profile.name}")
    
    def discover_new_jobs(self) -> List[DiscoveredJob]:
        """
        Discover new job notifications from all sources.
        
        Returns:
            List of newly discovered jobs
        """
        logger.info("Starting job discovery...")
        
        # Scrape sources
        if self.config.source_ids:
            # Scrape specific sources
            all_notifications = []
            for source_id in self.config.source_ids:
                notifications = self.scraper.scrape_source(source_id)
                all_notifications.extend(notifications)
        else:
            # Scrape high priority sources
            results = self.scraper.scrape_high_priority(self.config.min_priority)
            all_notifications = []
            for notifications in results.values():
                all_notifications.extend(notifications)
        
        # Filter notifications
        if self.config.active_only:
            all_notifications = self.scraper.filter_active_only(all_notifications)
        
        # Filter by date range
        cutoff_date = date.today() + timedelta(days=self.config.days_ahead)
        all_notifications = self.scraper.filter_by_date_range(
            all_notifications,
            start_date=date.today(),
            end_date=cutoff_date
        )
        
        # Detect duplicates (simple URL-based check)
        existing_urls = {job.notification.notification_url for job in self.discovered_jobs}
        new_notifications = [n for n in all_notifications if n.notification_url not in existing_urls]
        
        # Create DiscoveredJob objects
        new_jobs = [DiscoveredJob(notification=n) for n in new_notifications]
        
        logger.info(f"Discovered {len(new_jobs)} new jobs (filtered from {len(all_notifications)} total)")
        
        # Add to storage
        self.discovered_jobs.extend(new_jobs)
        self.last_check = datetime.utcnow()
        
        return new_jobs
    
    def check_eligibility_for_jobs(
        self,
        jobs: List[DiscoveredJob],
        profile: Optional[CandidateProfile] = None
    ) -> List[DiscoveredJob]:
        """
        Check eligibility for discovered jobs.
        
        Args:
            jobs: List of discovered jobs
            profile: Specific profile to check (None = check all profiles)
        
        Returns:
            List of jobs with eligibility results
        """
        if not jobs:
            return []
        
        profiles_to_check = [profile] if profile else list(self.candidate_profiles.values())
        
        if not profiles_to_check:
            logger.warning("No candidate profiles available for eligibility checking")
            return jobs
        
        logger.info(f"Checking eligibility for {len(jobs)} jobs against {len(profiles_to_check)} profiles")
        
        eligible_jobs = []
        
        for job in jobs:
            # Create basic eligibility rules from notification data
            rules = self._create_rules_from_notification(job.notification)
            
            if not rules:
                logger.debug(f"Could not create rules for: {job.notification.title}")
                continue
            
            # Check against each profile
            for candidate in profiles_to_check:
                try:
                    result = self.eligibility_checker.check_eligibility(candidate, rules)
                    
                    if result.eligible:
                        job.eligible = True
                        job.eligibility_result = result.dict()
                        job.matched_profile = candidate.name
                        eligible_jobs.append(job)
                        
                        logger.info(
                            f"✓ ELIGIBLE: {candidate.name} for {job.notification.title} "
                            f"(confidence: {result.confidence:.2f})"
                        )
                        break  # Found eligible profile
                
                except Exception as e:
                    logger.error(f"Eligibility check failed: {str(e)}")
                    continue
        
        return eligible_jobs
    
    def monitor_and_notify(self, notification_callback: Optional[Callable] = None) -> Dict[str, Any]:
        """
        Run complete monitoring cycle: discover + check eligibility + notify.
        
        Args:
            notification_callback: Function to call when eligible jobs found
        
        Returns:
            Dict with monitoring results
        """
        logger.info("=" * 70)
        logger.info("MONITORING CYCLE STARTED")
        logger.info("=" * 70)
        
        # Discover new jobs
        new_jobs = self.discover_new_jobs()
        
        # Auto-check eligibility if enabled
        eligible_jobs = []
        if self.config.auto_check_eligibility and new_jobs:
            eligible_jobs = self.check_eligibility_for_jobs(new_jobs)
        
        # Notify if enabled and callback provided
        if self.config.notify_on_eligible and eligible_jobs and notification_callback:
            try:
                notification_callback(eligible_jobs)
            except Exception as e:
                logger.error(f"Notification callback failed: {str(e)}")
        
        results = {
            "timestamp": datetime.utcnow().isoformat(),
            "total_discovered": len(new_jobs),
            "total_eligible": len(eligible_jobs),
            "new_jobs": [
                {
                    "title": job.notification.title,
                    "organization": job.notification.organization,
                    "url": job.notification.notification_url,
                    "deadline": job.notification.application_end_date.isoformat() if job.notification.application_end_date else None,
                    "days_remaining": job.notification.days_remaining()
                }
                for job in new_jobs
            ],
            "eligible_jobs": [
                {
                    "title": job.notification.title,
                    "organization": job.notification.organization,
                    "url": job.notification.notification_url,
                    "matched_profile": job.matched_profile,
                    "confidence": job.eligibility_result.get("confidence") if job.eligibility_result else None
                }
                for job in eligible_jobs
            ]
        }
        
        logger.info("=" * 70)
        logger.info(f"MONITORING CYCLE COMPLETE")
        logger.info(f"  New jobs discovered: {len(new_jobs)}")
        logger.info(f"  Eligible jobs found: {len(eligible_jobs)}")
        logger.info("=" * 70)
        
        return results
    
    def _create_rules_from_notification(self, notification: ScrapedNotification) -> Optional[EligibilityRules]:
        """
        Create basic eligibility rules from notification data.
        
        Note: This creates simplified rules. In production, would use
        LLM extraction (Phase 1) to get detailed requirements from PDFs.
        """
        if not notification.title:
            return None
        
        # Create basic age rule if age limits available
        age_rule = None
        if notification.age_min and notification.age_max:
            age_rule = AgeRule(
                min_age=notification.age_min,
                max_age=notification.age_max,
                reference_date=notification.application_end_date or date.today(),
                relaxations=AgeRule.get_standard_relaxations()
            )
        
        # Create basic qualification rule (would be extracted from PDF in production)
        qual_rule = None
        # Simple heuristic: if title contains "graduate", require bachelor's
        if "graduate" in notification.title.lower() or "cgl" in notification.title.lower():
            from app.core.eligibility.profile import EducationLevel
            qual_rule = QualificationRule(
                required_level=EducationLevel.BACHELORS,
                required_fields=[],
                allow_higher=True
            )
        
        return EligibilityRules(
            job_title=notification.title,
            job_code=notification.notification_id,
            age_rule=age_rule,
            qualification_rule=qual_rule
        )
    
    def get_upcoming_deadlines(self, days: int = 7) -> List[DiscoveredJob]:
        """Get jobs with deadlines in next N days."""
        cutoff_date = date.today() + timedelta(days=days)
        
        upcoming = []
        for job in self.discovered_jobs:
            deadline = job.notification.application_end_date
            if deadline and date.today() <= deadline <= cutoff_date:
                upcoming.append(job)
        
        # Sort by deadline
        upcoming.sort(key=lambda j: j.notification.application_end_date)
        
        return upcoming
    
    def get_eligible_jobs_for_profile(self, profile_name: str) -> List[DiscoveredJob]:
        """Get all eligible jobs for a specific candidate profile."""
        return [
            job for job in self.discovered_jobs
            if job.matched_profile == profile_name and job.eligible
        ]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get monitoring statistics."""
        total_jobs = len(self.discovered_jobs)
        active_jobs = len([j for j in self.discovered_jobs if j.notification.is_active()])
        eligible_jobs = len([j for j in self.discovered_jobs if j.eligible])
        
        # By source
        by_source = {}
        for job in self.discovered_jobs:
            source = job.notification.source_id
            by_source[source] = by_source.get(source, 0) + 1
        
        return {
            "total_jobs_discovered": total_jobs,
            "active_jobs": active_jobs,
            "eligible_jobs": eligible_jobs,
            "candidate_profiles": len(self.candidate_profiles),
            "by_source": by_source,
            "last_check": self.last_check.isoformat() if self.last_check else None
        }


logger.info("NotificationMonitor module loaded")

"""
BharatGov AI - Calendar Generator

Generate .ics calendar files with important recruitment dates.
"""

from typing import List, Optional
from pathlib import Path
from datetime import datetime, date, timedelta
from loguru import logger

from app.core.eligibility import CandidateProfile, EligibilityResult
from app.core.discovery import ScrapedNotification
from .generator import ReportConfig


class CalendarGenerator:
    """
    Generate iCalendar (.ics) files with recruitment dates.
    
    Creates calendar events for:
    - Application start/end dates
    - Exam dates
    - Result dates
    - Important deadlines
    """
    
    def __init__(self, config: ReportConfig):
        """Initialize calendar generator."""
        self.config = config
        logger.info("CalendarGenerator initialized")
    
    def generate(self, profile: CandidateProfile, result: EligibilityResult, filename: str) -> str:
        """
        Generate calendar file for single job.
        
        Args:
            profile: Candidate profile
            result: Eligibility result
            filename: Output filename (without extension)
        
        Returns:
            Path to generated .ics file
        """
        output_path = Path(self.config.output_dir) / f"{filename}.ics"
        
        logger.info(f"Generating calendar file: {output_path}")
        
        # Create iCalendar content
        events = []
        
        # Add a reminder event for eligible jobs
        if result.eligible:
            events.append(self._create_reminder_event(
                title=f"Apply: {result.job_title}",
                description=f"You are eligible for {result.job_title}. Don't forget to apply!",
                start_date=date.today() + timedelta(days=1)
            ))
        
        ics_content = self._generate_ics(events, f"Eligibility Report - {profile.name}")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(ics_content)
        
        logger.info(f"Calendar file generated: {output_path}")
        return str(output_path)
    
    def generate_from_notification(
        self,
        notification: ScrapedNotification,
        filename: Optional[str] = None
    ) -> str:
        """
        Generate calendar from notification with actual dates.
        
        Args:
            notification: Scraped notification with dates
            filename: Output filename (None = auto-generate)
        
        Returns:
            Path to generated .ics file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = notification.title.replace(" ", "_")[:30]
            filename = f"calendar_{safe_title}_{timestamp}"
        
        output_path = Path(self.config.output_dir) / f"{filename}.ics"
        
        logger.info(f"Generating calendar from notification: {notification.title}")
        
        events = []
        
        # Application start event
        if notification.application_start_date:
            events.append(self._create_event(
                title=f"🔔 Application Opens: {notification.title}",
                description=f"Application period starts for {notification.title}\nOrganization: {notification.organization}\nURL: {notification.notification_url}",
                start_date=notification.application_start_date,
                all_day=True
            ))
        
        # Application deadline event (with reminder)
        if notification.application_end_date:
            # Main deadline event
            events.append(self._create_event(
                title=f"⏰ Last Date to Apply: {notification.title}",
                description=f"Application deadline for {notification.title}\nOrganization: {notification.organization}\nURL: {notification.notification_url}",
                start_date=notification.application_end_date,
                all_day=True,
                alarm_days_before=1
            ))
            
            # Reminder 7 days before
            if notification.application_end_date - date.today() > timedelta(days=7):
                events.append(self._create_event(
                    title=f"📌 Reminder: {notification.title} - Apply Soon!",
                    description=f"Application closes in 7 days for {notification.title}",
                    start_date=notification.application_end_date - timedelta(days=7),
                    all_day=True
                ))
        
        # Exam date event
        if notification.exam_date:
            events.append(self._create_event(
                title=f"📝 Exam: {notification.title}",
                description=f"Examination date for {notification.title}\nOrganization: {notification.organization}",
                start_date=notification.exam_date,
                all_day=True,
                alarm_days_before=3
            ))
        
        ics_content = self._generate_ics(events, notification.title)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(ics_content)
        
        logger.info(f"Calendar with {len(events)} events generated: {output_path}")
        return str(output_path)
    
    def generate_multiple_notifications(
        self,
        notifications: List[ScrapedNotification],
        filename: Optional[str] = None
    ) -> str:
        """
        Generate calendar from multiple notifications.
        
        Args:
            notifications: List of notifications
            filename: Output filename (None = auto-generate)
        
        Returns:
            Path to generated .ics file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"calendar_multiple_{timestamp}"
        
        output_path = Path(self.config.output_dir) / f"{filename}.ics"
        
        logger.info(f"Generating calendar from {len(notifications)} notifications")
        
        events = []
        
        for notification in notifications:
            # Application deadline
            if notification.application_end_date and notification.application_end_date >= date.today():
                events.append(self._create_event(
                    title=f"⏰ Apply: {notification.title[:50]}",
                    description=f"{notification.organization}\nURL: {notification.notification_url}",
                    start_date=notification.application_end_date,
                    all_day=True
                ))
            
            # Exam date
            if notification.exam_date and notification.exam_date >= date.today():
                events.append(self._create_event(
                    title=f"📝 Exam: {notification.title[:50]}",
                    description=f"{notification.organization}",
                    start_date=notification.exam_date,
                    all_day=True
                ))
        
        ics_content = self._generate_ics(events, "Government Recruitment Calendar")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(ics_content)
        
        logger.info(f"Calendar with {len(events)} events generated: {output_path}")
        return str(output_path)
    
    def _create_event(
        self,
        title: str,
        description: str,
        start_date: date,
        all_day: bool = True,
        alarm_days_before: Optional[int] = None
    ) -> dict:
        """Create a calendar event dict."""
        event = {
            "summary": title,
            "description": description,
            "dtstart": start_date,
            "all_day": all_day,
            "alarm": alarm_days_before
        }
        return event
    
    def _create_reminder_event(self, title: str, description: str, start_date: date) -> dict:
        """Create a reminder event."""
        return self._create_event(title, description, start_date, all_day=True, alarm_days_before=0)
    
    def _generate_ics(self, events: List[dict], calendar_name: str) -> str:
        """
        Generate iCalendar content.
        
        Args:
            events: List of event dicts
            calendar_name: Calendar display name
        
        Returns:
            ICS content string
        """
        # Generate unique UID
        def generate_uid(index: int) -> str:
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            return f"{timestamp}-{index}@bharatgov.ai"
        
        # Format date/datetime for ICS
        def format_date(d: date, all_day: bool = True) -> str:
            if all_day:
                return d.strftime("%Y%m%d")
            else:
                # Convert to datetime at midnight
                dt = datetime.combine(d, datetime.min.time())
                return dt.strftime("%Y%m%dT%H%M%S")
        
        # Build ICS content
        ics_lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//BharatGov AI//Sarkari Bharti Mitra//EN",
            f"X-WR-CALNAME:{calendar_name}",
            "X-WR-TIMEZONE:Asia/Kolkata",
            "CALSCALE:GREGORIAN",
            "METHOD:PUBLISH"
        ]
        
        for i, event in enumerate(events):
            dtstart = format_date(event["dtstart"], event.get("all_day", True))
            dtstart_prop = f"DTSTART;VALUE=DATE:{dtstart}" if event.get("all_day") else f"DTSTART:{dtstart}"
            
            # Event
            ics_lines.extend([
                "BEGIN:VEVENT",
                dtstart_prop,
                f"SUMMARY:{event['summary']}",
                f"DESCRIPTION:{event['description'].replace(chr(10), '\\n')}",
                f"UID:{generate_uid(i)}",
                f"DTSTAMP:{datetime.now().strftime('%Y%m%dT%H%M%SZ')}",
                "STATUS:CONFIRMED",
                "TRANSP:TRANSPARENT"
            ])
            
            # Add alarm if specified
            if event.get("alarm") is not None:
                alarm_days = event["alarm"]
                ics_lines.extend([
                    "BEGIN:VALARM",
                    "ACTION:DISPLAY",
                    f"DESCRIPTION:Reminder: {event['summary']}",
                    f"TRIGGER:-P{alarm_days}D",
                    "END:VALARM"
                ])
            
            ics_lines.append("END:VEVENT")
        
        ics_lines.append("END:VCALENDAR")
        
        return "\r\n".join(ics_lines) + "\r\n"


logger.info("CalendarGenerator module loaded")

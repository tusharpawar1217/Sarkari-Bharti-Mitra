"""
Test script for Recruitment Discovery Agent - Task #14

Tests source registry, web scraper, and notification monitor.
"""

import sys
from pathlib import Path
from datetime import date
from colorama import init, Fore, Style

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.discovery import (
    SourceRegistry,
    SourceConfig,
    RecruitmentScraper,
    ScrapedNotification,
    NotificationMonitor,
    MonitorConfig
)
from app.core.eligibility import CandidateProfile, Category, Gender, DisabilityType, Qualification, EducationLevel

init(autoreset=True)


def print_header(text: str):
    """Print styled header."""
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}{text}")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")


def print_success(text: str):
    """Print success message."""
    print(f"{Fore.GREEN}✓ {text}{Style.RESET_ALL}")


def print_error(text: str):
    """Print error message."""
    print(f"{Fore.RED}✗ {text}{Style.RESET_ALL}")


def print_info(text: str):
    """Print info message."""
    print(f"{Fore.YELLOW}ℹ {text}{Style.RESET_ALL}")


def test_source_registry():
    """Test source registry."""
    print_header("TEST 1: Source Registry")
    
    try:
        # Get all sources
        all_sources = SourceRegistry.get_all_sources()
        print_success(f"Loaded {len(all_sources)} recruitment sources")
        
        # Test major sources
        major_sources = ["upsc", "ssc", "railway_rrb", "mpsc_maharashtra"]
        for source_id in major_sources:
            source = SourceRegistry.get_source_by_id(source_id)
            if source:
                print_info(f"  ✓ {source.name} ({source.source_type})")
            else:
                print_error(f"  ✗ {source_id} not found")
        
        # Get by type
        govt_portals = SourceRegistry.get_sources_by_type("government_portal")
        print_success(f"Government portals: {len(govt_portals)}")
        
        # Get by tag
        central_sources = SourceRegistry.get_sources_by_tag("central")
        print_success(f"Central govt sources: {len(central_sources)}")
        
        # Get high priority
        high_priority = SourceRegistry.get_high_priority_sources(min_priority=8)
        print_success(f"High priority sources (≥8): {len(high_priority)}")
        for source in high_priority:
            print_info(f"  Priority {source.priority}: {source.name}")
        
        # Get enabled sources
        enabled = SourceRegistry.get_enabled_sources()
        print_success(f"Enabled sources: {len(enabled)}")
        
        return True
        
    except Exception as e:
        print_error(f"Source registry test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_scraper():
    """Test recruitment scraper."""
    print_header("TEST 2: Recruitment Scraper")
    
    try:
        scraper = RecruitmentScraper()
        print_success("Scraper initialized")
        
        # Scrape UPSC (mock data)
        upsc_notifs = scraper.scrape_source("upsc")
        print_success(f"UPSC: Scraped {len(upsc_notifs)} notifications")
        
        for notif in upsc_notifs:
            print_info(f"  - {notif.title}")
            print_info(f"    Vacancies: {notif.total_vacancies}, Age: {notif.age_min}-{notif.age_max}")
            print_info(f"    Deadline: {notif.application_end_date}, Active: {notif.is_active()}")
            if notif.application_end_date:
                days_left = notif.days_remaining()
                print_info(f"    Days remaining: {days_left}")
        
        # Scrape SSC
        ssc_notifs = scraper.scrape_source("ssc")
        print_success(f"SSC: Scraped {len(ssc_notifs)} notifications")
        
        # Scrape all high priority
        all_results = scraper.scrape_high_priority(min_priority=8)
        total = sum(len(notifs) for notifs in all_results.values())
        print_success(f"High priority scrape: {total} notifications from {len(all_results)} sources")
        
        # Test filtering
        all_notifs = []
        for notifs in all_results.values():
            all_notifs.extend(notifs)
        
        active_notifs = scraper.filter_active_only(all_notifs)
        print_success(f"Active notifications: {len(active_notifs)}/{len(all_notifs)}")
        
        # Test sorting by deadline
        sorted_notifs = scraper.sort_by_deadline(active_notifs, ascending=True)
        print_success(f"Sorted by deadline (earliest first)")
        for notif in sorted_notifs[:3]:
            print_info(f"  {notif.title}: {notif.application_end_date}")
        
        return True
        
    except Exception as e:
        print_error(f"Scraper test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_notification_monitor():
    """Test notification monitor."""
    print_header("TEST 3: Notification Monitor")
    
    try:
        # Create monitor config
        config = MonitorConfig(
            enabled=True,
            check_interval_hours=24,
            min_priority=8,
            active_only=True,
            auto_check_eligibility=True
        )
        
        monitor = NotificationMonitor(config)
        print_success("Monitor initialized")
        
        # Add candidate profiles
        profile1 = CandidateProfile(
            name="Amit Kumar",
            date_of_birth=date(1996, 5, 15),
            gender=Gender.MALE,
            category=Category.OBC,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            domicile_state="Maharashtra",
            qualifications=[
                Qualification(
                    level=EducationLevel.BACHELORS,
                    field="Engineering",
                    year_of_completion=2018,
                    percentage=72.0
                )
            ],
            work_experience_years=4.0
        )
        
        profile2 = CandidateProfile(
            name="Priya Sharma",
            date_of_birth=date(1998, 8, 20),
            gender=Gender.FEMALE,
            category=Category.GENERAL,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            domicile_state="Maharashtra",
            qualifications=[
                Qualification(
                    level=EducationLevel.BACHELORS,
                    field="Commerce",
                    year_of_completion=2020,
                    percentage=78.5
                )
            ],
            work_experience_years=2.0
        )
        
        monitor.add_candidate_profile(profile1)
        monitor.add_candidate_profile(profile2)
        print_success(f"Added {len(monitor.candidate_profiles)} candidate profiles")
        
        # Discover jobs
        new_jobs = monitor.discover_new_jobs()
        print_success(f"Discovered {len(new_jobs)} new jobs")
        
        for job in new_jobs[:5]:
            notif = job.notification
            print_info(f"  - {notif.title}")
            print_info(f"    Organization: {notif.organization}")
            print_info(f"    Source: {notif.source_id}")
            print_info(f"    Deadline: {notif.application_end_date}")
        
        # Check eligibility
        if new_jobs:
            eligible_jobs = monitor.check_eligibility_for_jobs(new_jobs)
            print_success(f"Eligible jobs found: {len(eligible_jobs)}")
            
            for job in eligible_jobs:
                print_info(f"  ✓ {job.notification.title}")
                print_info(f"    Matched: {job.matched_profile}")
                if job.eligibility_result:
                    print_info(f"    Confidence: {job.eligibility_result.get('confidence', 0):.2f}")
        
        # Get statistics
        stats = monitor.get_statistics()
        print_success("Monitor statistics:")
        print_info(f"  Total jobs discovered: {stats['total_jobs_discovered']}")
        print_info(f"  Active jobs: {stats['active_jobs']}")
        print_info(f"  Eligible jobs: {stats['eligible_jobs']}")
        print_info(f"  Candidate profiles: {stats['candidate_profiles']}")
        print_info(f"  By source: {stats['by_source']}")
        
        return True
        
    except Exception as e:
        print_error(f"Monitor test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_monitoring_cycle():
    """Test complete monitoring cycle."""
    print_header("TEST 4: Complete Monitoring Cycle")
    
    try:
        # Setup monitor
        config = MonitorConfig(
            enabled=True,
            min_priority=9,  # High priority only
            auto_check_eligibility=True,
            notify_on_eligible=True
        )
        
        monitor = NotificationMonitor(config)
        
        # Add profile
        profile = CandidateProfile(
            name="Test Candidate",
            date_of_birth=date(1995, 1, 1),
            gender=Gender.MALE,
            category=Category.GENERAL,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            qualifications=[
                Qualification(
                    level=EducationLevel.BACHELORS,
                    field="Any",
                    year_of_completion=2017
                )
            ]
        )
        monitor.add_candidate_profile(profile)
        
        # Custom notification callback
        def on_eligible_jobs(jobs):
            print_success(f"NOTIFICATION: {len(jobs)} eligible jobs found!")
            for job in jobs:
                print_info(f"  → {job.notification.title} ({job.notification.organization})")
        
        # Run monitoring cycle
        results = monitor.monitor_and_notify(notification_callback=on_eligible_jobs)
        
        print_success("Monitoring cycle completed")
        print_info(f"  Timestamp: {results['timestamp']}")
        print_info(f"  Total discovered: {results['total_discovered']}")
        print_info(f"  Total eligible: {results['total_eligible']}")
        
        # Get upcoming deadlines
        upcoming = monitor.get_upcoming_deadlines(days=30)
        print_success(f"Upcoming deadlines (30 days): {len(upcoming)}")
        
        return True
        
    except Exception as e:
        print_error(f"Monitoring cycle test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_scraped_notification_model():
    """Test ScrapedNotification model."""
    print_header("TEST 5: ScrapedNotification Model")
    
    try:
        # Create notification
        notif = ScrapedNotification(
            source_id="upsc",
            title="Test Notification",
            organization="Test Org",
            post_name="Test Post",
            notification_url="https://example.com/notification",
            published_date=date(2024, 1, 1),
            application_start_date=date(2024, 1, 1),
            application_end_date=date(2024, 12, 31),
            total_vacancies=100,
            age_min=21,
            age_max=30,
            tags=["test", "example"]
        )
        
        print_success("Created notification")
        print_info(f"  Title: {notif.title}")
        print_info(f"  Active: {notif.is_active()}")
        print_info(f"  Days remaining: {notif.days_remaining()}")
        
        # Test JSON encoding
        notif_dict = notif.dict()
        print_success(f"JSON serialization works ({len(notif_dict)} fields)")
        
        return True
        
    except Exception as e:
        print_error(f"ScrapedNotification test failed: {str(e)}")
        return False


def main():
    """Run all tests."""
    print(f"\n{Fore.MAGENTA}{'='*70}")
    print(f"{Fore.MAGENTA}BharatGov AI - Recruitment Discovery Tests (Task #14)")
    print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}\n")
    
    tests = [
        ("Source Registry", test_source_registry),
        ("Recruitment Scraper", test_scraper),
        ("Notification Monitor", test_notification_monitor),
        ("Complete Monitoring Cycle", test_monitoring_cycle),
        ("ScrapedNotification Model", test_scraped_notification_model)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print_error(f"Test '{test_name}' crashed: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    print_header("TEST SUMMARY")
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = f"{Fore.GREEN}✓ PASSED" if success else f"{Fore.RED}✗ FAILED"
        print(f"{status}{Style.RESET_ALL} - {test_name}")
    
    print(f"\n{Fore.CYAN}Total: {passed}/{total} tests passed{Style.RESET_ALL}")
    
    if passed == total:
        print(f"\n{Fore.GREEN}{'='*70}")
        print(f"{Fore.GREEN}✓ ALL TESTS PASSED - Discovery Agent Ready!")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}\n")
        return 0
    else:
        print(f"\n{Fore.RED}{'='*70}")
        print(f"{Fore.RED}✗ SOME TESTS FAILED")
        print(f"{Fore.RED}{'='*70}{Style.RESET_ALL}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())

"""
Test script for Eligibility Report Generator - Task #15

Tests report generation in multiple formats (PDF, HTML, JSON, Markdown, Calendar).
"""

import sys
from pathlib import Path
from datetime import date, datetime
from colorama import init, Fore, Style

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.reports import ReportGenerator, ReportConfig, ReportFormat, CalendarGenerator
from app.core.eligibility import (
    CandidateProfile,
    EligibilityChecker,
    EligibilityRules,
    AgeRule,
    QualificationRule,
    Category,
    Gender,
    DisabilityType,
    Qualification,
    EducationLevel
)
from app.core.discovery import ScrapedNotification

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


def create_test_profile() -> CandidateProfile:
    """Create a test candidate profile."""
    return CandidateProfile(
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
                field="Engineering - Computer Science",
                institution="University of Mumbai",
                year_of_completion=2018,
                percentage=75.5
            )
        ],
        work_experience_years=4.0
    )


def create_test_eligibility_result(profile: CandidateProfile):
    """Create a test eligibility result."""
    rules = EligibilityRules(
        job_title="Junior Engineer (Civil)",
        job_code="JE-2024-001",
        age_rule=AgeRule(
            min_age=21,
            max_age=30,
            reference_date=date(2024, 1, 1),
            relaxations=AgeRule.get_standard_relaxations()
        ),
        qualification_rule=QualificationRule(
            required_level=EducationLevel.BACHELORS,
            required_fields=["Engineering"],
            allow_higher=True
        )
    )
    
    checker = EligibilityChecker()
    result = checker.check_eligibility(profile, rules)
    return result


def test_html_report():
    """Test HTML report generation."""
    print_header("TEST 1: HTML Report Generation")
    
    try:
        profile = create_test_profile()
        result = create_test_eligibility_result(profile)
        
        config = ReportConfig(format=ReportFormat.HTML, output_dir="./test_reports")
        generator = ReportGenerator(config)
        
        filepath = generator.generate_eligibility_report(profile, result)
        print_success(f"HTML report generated: {filepath}")
        
        # Check if file exists
        if Path(filepath).exists():
            file_size = Path(filepath).stat().st_size
            print_info(f"  File size: {file_size} bytes")
            print_info(f"  Status: {'ELIGIBLE' if result.eligible else 'NOT ELIGIBLE'}")
            return True
        else:
            print_error(f"  File not found: {filepath}")
            return False
        
    except Exception as e:
        print_error(f"HTML report test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_json_report():
    """Test JSON report generation."""
    print_header("TEST 2: JSON Report Generation")
    
    try:
        profile = create_test_profile()
        result = create_test_eligibility_result(profile)
        
        config = ReportConfig(format=ReportFormat.JSON, output_dir="./test_reports")
        generator = ReportGenerator(config)
        
        filepath = generator.generate_eligibility_report(profile, result)
        print_success(f"JSON report generated: {filepath}")
        
        # Read and validate JSON
        import json
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print_info(f"  Candidate: {data['candidate']['name']}")
        print_info(f"  Job: {data['eligibility']['job_title']}")
        print_info(f"  Eligible: {data['eligibility']['eligible']}")
        print_info(f"  Confidence: {data['eligibility']['confidence']:.2f}")
        
        return True
        
    except Exception as e:
        print_error(f"JSON report test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_markdown_report():
    """Test Markdown report generation."""
    print_header("TEST 3: Markdown Report Generation")
    
    try:
        profile = create_test_profile()
        result = create_test_eligibility_result(profile)
        
        config = ReportConfig(format=ReportFormat.MARKDOWN, output_dir="./test_reports")
        generator = ReportGenerator(config)
        
        filepath = generator.generate_eligibility_report(profile, result)
        print_success(f"Markdown report generated: {filepath}")
        
        # Read and show preview
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        print_info(f"  Lines: {len(lines)}")
        print_info(f"  Preview: {lines[0] if lines else 'Empty'}")
        
        return True
        
    except Exception as e:
        print_error(f"Markdown report test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_pdf_report():
    """Test PDF report generation."""
    print_header("TEST 4: PDF Report Generation")
    
    try:
        profile = create_test_profile()
        result = create_test_eligibility_result(profile)
        
        config = ReportConfig(format=ReportFormat.PDF, output_dir="./test_reports")
        generator = ReportGenerator(config)
        
        filepath = generator.generate_eligibility_report(profile, result)
        print_success(f"PDF report generated: {filepath}")
        
        # Note: Mock implementation generates .txt file
        txt_path = Path(filepath).with_suffix('.txt')
        if txt_path.exists():
            file_size = txt_path.stat().st_size
            print_info(f"  Generated text file (mock PDF): {txt_path}")
            print_info(f"  File size: {file_size} bytes")
            print_info("  Note: Install ReportLab for actual PDF generation")
            return True
        else:
            print_error(f"  File not found: {txt_path}")
            return False
        
    except Exception as e:
        print_error(f"PDF report test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_multiple_jobs_report():
    """Test multiple jobs report generation."""
    print_header("TEST 5: Multiple Jobs Report")
    
    try:
        profile = create_test_profile()
        
        # Create multiple eligibility results
        jobs = [
            ("Junior Engineer", "JE-2024-001"),
            ("Senior Engineer", "SE-2024-002"),
            ("Technical Assistant", "TA-2024-003")
        ]
        
        results = []
        checker = EligibilityChecker()
        
        for job_title, job_code in jobs:
            rules = EligibilityRules(
                job_title=job_title,
                job_code=job_code,
                age_rule=AgeRule(min_age=21, max_age=30, relaxations=AgeRule.get_standard_relaxations()),
                qualification_rule=QualificationRule(
                    required_level=EducationLevel.BACHELORS,
                    required_fields=["Engineering"],
                    allow_higher=True
                )
            )
            result = checker.check_eligibility(profile, rules)
            results.append(result)
        
        print_info(f"  Created {len(results)} eligibility results")
        
        # Generate HTML report
        config = ReportConfig(format=ReportFormat.HTML, output_dir="./test_reports")
        generator = ReportGenerator(config)
        
        filepath = generator.generate_multiple_jobs_report(profile, results)
        print_success(f"Multiple jobs report generated: {filepath}")
        
        eligible_count = sum(1 for r in results if r.eligible)
        print_info(f"  Eligible jobs: {eligible_count}/{len(results)}")
        
        return True
        
    except Exception as e:
        print_error(f"Multiple jobs report test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_calendar_generation():
    """Test calendar (.ics) generation."""
    print_header("TEST 6: Calendar Generation")
    
    try:
        # Create test notification with dates
        notification = ScrapedNotification(
            source_id="upsc",
            title="UPSC Civil Services Examination 2024",
            organization="Union Public Service Commission",
            post_name="Civil Services",
            notification_url="https://www.upsc.gov.in/recruitment/civil-services-2024",
            application_start_date=date(2024, 2, 15),
            application_end_date=date(2024, 3, 20),
            exam_date=date(2024, 6, 2),
            total_vacancies=1000,
            age_min=21,
            age_max=32
        )
        
        config = ReportConfig(output_dir="./test_reports")
        calendar_gen = CalendarGenerator(config)
        
        filepath = calendar_gen.generate_from_notification(notification, "test_calendar")
        print_success(f"Calendar file generated: {filepath}")
        
        # Read and show preview
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        event_count = content.count("BEGIN:VEVENT")
        print_info(f"  Events: {event_count}")
        print_info(f"  Format: iCalendar (.ics)")
        print_info(f"  Compatible with: Google Calendar, Outlook, Apple Calendar")
        
        return True
        
    except Exception as e:
        print_error(f"Calendar generation test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_calendar_multiple_notifications():
    """Test calendar with multiple notifications."""
    print_header("TEST 7: Multiple Notifications Calendar")
    
    try:
        notifications = [
            ScrapedNotification(
                source_id="upsc",
                title="UPSC Civil Services 2024",
                organization="UPSC",
                notification_url="https://upsc.gov.in/1",
                application_end_date=date(2024, 3, 20),
                exam_date=date(2024, 6, 2)
            ),
            ScrapedNotification(
                source_id="ssc",
                title="SSC CGL 2024",
                organization="SSC",
                notification_url="https://ssc.nic.in/1",
                application_end_date=date(2024, 3, 25),
                exam_date=date(2024, 5, 15)
            ),
            ScrapedNotification(
                source_id="railway_rrb",
                title="RRB NTPC 2024",
                organization="RRB",
                notification_url="https://rrbcdg.gov.in/1",
                application_end_date=date(2024, 3, 10),
                exam_date=date(2024, 5, 1)
            )
        ]
        
        config = ReportConfig(output_dir="./test_reports")
        calendar_gen = CalendarGenerator(config)
        
        filepath = calendar_gen.generate_multiple_notifications(notifications, "test_calendar_multiple")
        print_success(f"Multiple notifications calendar generated: {filepath}")
        
        # Read and count events
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        event_count = content.count("BEGIN:VEVENT")
        print_info(f"  Notifications: {len(notifications)}")
        print_info(f"  Calendar events: {event_count}")
        
        return True
        
    except Exception as e:
        print_error(f"Multiple notifications calendar test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_report_config():
    """Test report configuration."""
    print_header("TEST 8: Report Configuration")
    
    try:
        # Test custom config
        config = ReportConfig(
            format=ReportFormat.HTML,
            include_provisions=True,
            include_documents=True,
            include_recommendations=True,
            primary_color="#FF6B6B",
            secondary_color="#4ECDC4",
            output_dir="./test_reports",
            filename_prefix="custom_report"
        )
        
        print_success("Custom report config created")
        print_info(f"  Format: {config.format}")
        print_info(f"  Primary color: {config.primary_color}")
        print_info(f"  Output dir: {config.output_dir}")
        print_info(f"  Filename prefix: {config.filename_prefix}")
        
        # Test that output directory is created
        output_path = Path(config.output_dir)
        if output_path.exists():
            print_success(f"  Output directory exists: {output_path}")
        else:
            print_error(f"  Output directory not found: {output_path}")
            return False
        
        return True
        
    except Exception as e:
        print_error(f"Report config test failed: {str(e)}")
        return False


def main():
    """Run all tests."""
    print(f"\n{Fore.MAGENTA}{'='*70}")
    print(f"{Fore.MAGENTA}BharatGov AI - Report Generator Tests (Task #15)")
    print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}\n")
    
    tests = [
        ("HTML Report Generation", test_html_report),
        ("JSON Report Generation", test_json_report),
        ("Markdown Report Generation", test_markdown_report),
        ("PDF Report Generation", test_pdf_report),
        ("Multiple Jobs Report", test_multiple_jobs_report),
        ("Calendar Generation", test_calendar_generation),
        ("Multiple Notifications Calendar", test_calendar_multiple_notifications),
        ("Report Configuration", test_report_config)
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
        print(f"{Fore.GREEN}✓ ALL TESTS PASSED - Report Generator Ready!")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}\n")
        
        # Show generated files
        reports_dir = Path("./test_reports")
        if reports_dir.exists():
            files = list(reports_dir.glob("*"))
            if files:
                print(f"{Fore.CYAN}Generated Files ({len(files)}):{Style.RESET_ALL}")
                for f in sorted(files):
                    print(f"  - {f.name}")
        
        return 0
    else:
        print(f"\n{Fore.RED}{'='*70}")
        print(f"{Fore.RED}✗ SOME TESTS FAILED")
        print(f"{Fore.RED}{'='*70}{Style.RESET_ALL}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())

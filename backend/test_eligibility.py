"""
Test script for Eligibility Engine - Task #12

Tests candidate profile management, eligibility rules, and checking engine.
"""

import sys
from pathlib import Path
from datetime import date, timedelta
from colorama import init, Fore, Style

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.eligibility import (
    CandidateProfile,
    ProfileManager,
    EligibilityChecker,
    EligibilityRules,
    AgeRule,
    QualificationRule,
    ExperienceRule,
    DomicileRule,
    CategoryRule,
    DisabilityRule,
    Category,
    Gender,
    DisabilityType,
    EducationLevel,
    Qualification
)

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


def test_candidate_profile():
    """Test candidate profile creation and validation."""
    print_header("TEST 1: Candidate Profile Creation")
    
    try:
        # Test 1: Valid profile
        profile = CandidateProfile(
            name="Rahul Sharma",
            date_of_birth=date(1995, 6, 15),
            gender=Gender.MALE,
            category=Category.OBC,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            is_ex_serviceman=False,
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
            work_experience_years=3.5
        )
        
        print_success(f"Profile created: {profile.name}")
        print_info(f"  Age: {profile.calculate_age()} years")
        print_info(f"  Category: {profile.category}")
        highest_qual = profile.get_highest_qualification()
        qual_level = highest_qual.level if isinstance(highest_qual.level, str) else highest_qual.level.value
        print_info(f"  Highest Qualification: {qual_level}")
        
        # Test 2: Profile with disability
        profile_pwd = CandidateProfile(
            name="Priya Patel",
            date_of_birth=date(1998, 3, 20),
            gender=Gender.FEMALE,
            category=Category.GENERAL,
            is_pwd=True,
            disability_type=DisabilityType.LOCOMOTOR,
            disability_percentage=45.0,
            domicile_state="Gujarat",
            qualifications=[
                Qualification(
                    level=EducationLevel.BACHELORS,
                    field="Commerce",
                    year_of_completion=2020,
                    percentage=82.3
                )
            ],
            work_experience_years=2.0
        )
        
        print_success(f"Profile with disability created: {profile_pwd.name}")
        dis_type = profile_pwd.disability_type if isinstance(profile_pwd.disability_type, str) else profile_pwd.disability_type.value
        print_info(f"  Disability: {dis_type} ({profile_pwd.disability_percentage}%)")
        
        # Test 3: Age calculation
        reference_date = date(2024, 1, 1)
        age = profile.calculate_age(reference_date)
        print_success(f"Age calculation: {age} years as of {reference_date}")
        
        return True
        
    except Exception as e:
        print_error(f"Profile creation failed: {str(e)}")
        return False


def test_profile_manager():
    """Test profile management."""
    print_header("TEST 2: Profile Manager")
    
    try:
        manager = ProfileManager()
        
        # Create profiles
        profile_data = {
            "name": "Test Candidate",
            "date_of_birth": "1996-04-10",
            "gender": "female",
            "category": "sc",
            "is_pwd": False,
            "disability_type": "none",
            "domicile_state": "Maharashtra",
            "qualifications": [
                {
                    "level": "bachelors",
                    "field": "Arts",
                    "year_of_completion": 2019,
                    "percentage": 68.0
                }
            ],
            "work_experience_years": 2.5
        }
        
        profile = manager.create_profile(profile_data)
        print_success(f"Created profile: {profile.name}")
        
        # Retrieve profile
        retrieved = manager.get_profile("Test Candidate")
        print_success(f"Retrieved profile: {retrieved.name}")
        
        # Update profile
        updated = manager.update_profile("Test Candidate", {"work_experience_years": 3.0})
        print_success(f"Updated experience: {updated.work_experience_years} years")
        
        # Delete profile
        deleted = manager.delete_profile("Test Candidate")
        print_success(f"Deleted profile: {deleted}")
        
        return True
        
    except Exception as e:
        print_error(f"Profile manager test failed: {str(e)}")
        return False


def test_age_rule():
    """Test age eligibility rules."""
    print_header("TEST 3: Age Eligibility Rules")
    
    try:
        # Create age rule with standard relaxations
        age_rule = AgeRule(
            min_age=21,
            max_age=30,
            relaxations=AgeRule.get_standard_relaxations()
        )
        
        # Test Case 1: General category, age 25 (eligible)
        profile1 = CandidateProfile(
            name="General Candidate",
            date_of_birth=date(1999, 1, 1),
            gender=Gender.MALE,
            category=Category.GENERAL,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            qualifications=[]
        )
        
        result1 = age_rule.check(profile1)
        print_success(f"General (Age {result1['age']}): {'ELIGIBLE' if result1['eligible'] else 'NOT ELIGIBLE'}")
        print_info(f"  Max age: {result1['max_age']}, Effective max: {result1['effective_max_age']}")
        
        # Test Case 2: OBC category, age 32 (eligible with relaxation)
        profile2 = CandidateProfile(
            name="OBC Candidate",
            date_of_birth=date(1992, 1, 1),
            gender=Gender.FEMALE,
            category=Category.OBC,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            qualifications=[]
        )
        
        result2 = age_rule.check(profile2)
        print_success(f"OBC (Age {result2['age']}): {'ELIGIBLE' if result2['eligible'] else 'NOT ELIGIBLE'}")
        print_info(f"  Relaxation: +{result2['relaxation_applied']} years")
        
        # Test Case 3: PwBD + OBC, age 44 (eligible with combined relaxation)
        profile3 = CandidateProfile(
            name="PwBD OBC Candidate",
            date_of_birth=date(1980, 1, 1),
            gender=Gender.MALE,
            category=Category.OBC,
            is_pwd=True,
            disability_type=DisabilityType.BLINDNESS,
            disability_percentage=60.0,
            qualifications=[]
        )
        
        result3 = age_rule.check(profile3)
        print_success(f"PwBD+OBC (Age {result3['age']}): {'ELIGIBLE' if result3['eligible'] else 'NOT ELIGIBLE'}")
        print_info(f"  Relaxation: +{result3['relaxation_applied']} years (3 OBC + 15 PwBD)")
        
        # Test Case 4: Too young
        profile4 = CandidateProfile(
            name="Young Candidate",
            date_of_birth=date(2005, 1, 1),
            gender=Gender.FEMALE,
            category=Category.GENERAL,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            qualifications=[]
        )
        
        result4 = age_rule.check(profile4)
        print_error(f"Too Young (Age {result4['age']}): {'ELIGIBLE' if result4['eligible'] else 'NOT ELIGIBLE'}")
        if 'reason' in result4:
            print_info(f"  Reason: {result4['reason']}")
        
        return True
        
    except Exception as e:
        print_error(f"Age rule test failed: {str(e)}")
        return False


def test_qualification_rule():
    """Test qualification eligibility rules."""
    print_header("TEST 4: Qualification Eligibility Rules")
    
    try:
        # Create qualification rule
        qual_rule = QualificationRule(
            required_level=EducationLevel.BACHELORS,
            required_fields=["Engineering"],
            allow_higher=True
        )
        
        # Test Case 1: Bachelors in Engineering (eligible)
        profile1 = CandidateProfile(
            name="Engineer",
            date_of_birth=date(1995, 1, 1),
            gender=Gender.MALE,
            category=Category.GENERAL,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            qualifications=[
                Qualification(
                    level=EducationLevel.BACHELORS,
                    field="Engineering - Civil",
                    year_of_completion=2018
                )
            ]
        )
        
        result1 = qual_rule.check(profile1)
        print_success(f"Bachelors Engineering: {'ELIGIBLE' if result1['eligible'] else 'NOT ELIGIBLE'}")
        
        # Test Case 2: Masters in Engineering (eligible - higher allowed)
        profile2 = CandidateProfile(
            name="Masters Engineer",
            date_of_birth=date(1993, 1, 1),
            gender=Gender.FEMALE,
            category=Category.GENERAL,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            qualifications=[
                Qualification(
                    level=EducationLevel.MASTERS,
                    field="Engineering - Computer Science",
                    year_of_completion=2020
                )
            ]
        )
        
        result2 = qual_rule.check(profile2)
        print_success(f"Masters Engineering: {'ELIGIBLE' if result2['eligible'] else 'NOT ELIGIBLE'}")
        
        # Test Case 3: Bachelors in Arts (not eligible - wrong field)
        profile3 = CandidateProfile(
            name="Arts Graduate",
            date_of_birth=date(1996, 1, 1),
            gender=Gender.MALE,
            category=Category.GENERAL,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            qualifications=[
                Qualification(
                    level=EducationLevel.BACHELORS,
                    field="Arts - History",
                    year_of_completion=2019
                )
            ]
        )
        
        result3 = qual_rule.check(profile3)
        print_error(f"Bachelors Arts: {'ELIGIBLE' if result3['eligible'] else 'NOT ELIGIBLE'}")
        if 'reason' in result3:
            print_info(f"  Reason: {result3['reason']}")
        
        return True
        
    except Exception as e:
        print_error(f"Qualification rule test failed: {str(e)}")
        return False


def test_complete_eligibility_check():
    """Test complete eligibility checking."""
    print_header("TEST 5: Complete Eligibility Check")
    
    try:
        # Create candidate profile
        profile = CandidateProfile(
            name="Amit Kumar",
            date_of_birth=date(1996, 8, 15),
            gender=Gender.MALE,
            category=Category.OBC,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            is_ex_serviceman=False,
            domicile_state="Maharashtra",
            qualifications=[
                Qualification(
                    level=EducationLevel.BACHELORS,
                    field="Engineering - Mechanical",
                    institution="VJTI Mumbai",
                    year_of_completion=2018,
                    percentage=72.5
                )
            ],
            work_experience_years=4.0
        )
        
        # Create eligibility rules for a job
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
            ),
            experience_rule=ExperienceRule(
                min_years=2.0,
                max_years=10.0
            ),
            domicile_rule=DomicileRule(
                required_states=["Maharashtra", "All India"]
            )
        )
        
        # Check eligibility
        checker = EligibilityChecker()
        result = checker.check_eligibility(profile, rules)
        
        print_success(f"Candidate: {result.candidate_name}")
        print_success(f"Job: {result.job_title}")
        print_success(f"Status: {'✓ ELIGIBLE' if result.eligible else '✗ NOT ELIGIBLE'}")
        print_info(f"Confidence: {result.confidence:.2f}")
        
        print(f"\n{Fore.CYAN}Rule-wise Results:{Style.RESET_ALL}")
        for rule in result.rules_checked:
            status = "✓" if rule.get("eligible", False) else "✗"
            rule_type = rule.get("rule_type", "unknown").upper()
            print(f"  {status} {rule_type}")
            if not rule.get("eligible", False) and "reason" in rule:
                print(f"      Reason: {rule['reason']}")
        
        print(f"\n{Fore.CYAN}Recommendations:{Style.RESET_ALL}")
        for rec in result.recommendations:
            print(f"  • {rec}")
        
        # Print full summary
        print(f"\n{Fore.CYAN}Summary:{Style.RESET_ALL}")
        print(result.get_summary())
        
        return True
        
    except Exception as e:
        print_error(f"Complete eligibility check failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_multiple_jobs():
    """Test checking eligibility for multiple jobs."""
    print_header("TEST 6: Multiple Jobs Eligibility Check")
    
    try:
        # Create candidate profile
        profile = CandidateProfile(
            name="Sneha Deshmukh",
            date_of_birth=date(1997, 5, 10),
            gender=Gender.FEMALE,
            category=Category.GENERAL,
            is_pwd=False,
            disability_type=DisabilityType.NONE,
            domicile_state="Maharashtra",
            qualifications=[
                Qualification(
                    level=EducationLevel.BACHELORS,
                    field="Commerce",
                    year_of_completion=2019,
                    percentage=78.5
                )
            ],
            work_experience_years=3.0
        )
        
        # Create multiple job rules
        jobs_rules = [
            EligibilityRules(
                job_title="Clerk",
                job_code="CLK-2024-001",
                age_rule=AgeRule(min_age=18, max_age=28, relaxations=AgeRule.get_standard_relaxations()),
                qualification_rule=QualificationRule(
                    required_level=EducationLevel.BACHELORS,
                    required_fields=[],
                    allow_higher=True
                )
            ),
            EligibilityRules(
                job_title="Accountant",
                job_code="ACC-2024-002",
                age_rule=AgeRule(min_age=21, max_age=30, relaxations=AgeRule.get_standard_relaxations()),
                qualification_rule=QualificationRule(
                    required_level=EducationLevel.BACHELORS,
                    required_fields=["Commerce"],
                    allow_higher=True
                ),
                experience_rule=ExperienceRule(min_years=2.0)
            ),
            EligibilityRules(
                job_title="Engineer",
                job_code="ENG-2024-003",
                age_rule=AgeRule(min_age=21, max_age=32, relaxations=AgeRule.get_standard_relaxations()),
                qualification_rule=QualificationRule(
                    required_level=EducationLevel.BACHELORS,
                    required_fields=["Engineering"],
                    allow_higher=True
                )
            )
        ]
        
        # Check eligibility for all jobs
        checker = EligibilityChecker()
        results = checker.check_multiple_jobs(profile, jobs_rules)
        
        print_success(f"Checked {profile.name} against {len(results)} jobs")
        print_info(f"Eligible for: {sum(1 for r in results if r.eligible)} jobs")
        
        print(f"\n{Fore.CYAN}Results (sorted by eligibility):{Style.RESET_ALL}")
        for i, result in enumerate(results, 1):
            status = "✓ ELIGIBLE" if result.eligible else "✗ NOT ELIGIBLE"
            print(f"\n  {i}. {result.job_title} ({result.job_code})")
            print(f"     Status: {status} (Confidence: {result.confidence:.2f})")
        
        return True
        
    except Exception as e:
        print_error(f"Multiple jobs test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print(f"\n{Fore.MAGENTA}{'='*70}")
    print(f"{Fore.MAGENTA}BharatGov AI - Eligibility Engine Tests (Task #12)")
    print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}\n")
    
    tests = [
        ("Candidate Profile Creation", test_candidate_profile),
        ("Profile Manager", test_profile_manager),
        ("Age Eligibility Rules", test_age_rule),
        ("Qualification Eligibility Rules", test_qualification_rule),
        ("Complete Eligibility Check", test_complete_eligibility_check),
        ("Multiple Jobs Check", test_multiple_jobs)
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
        print(f"{Fore.GREEN}✓ ALL TESTS PASSED - Eligibility Engine Ready!")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}\n")
        return 0
    else:
        print(f"\n{Fore.RED}{'='*70}")
        print(f"{Fore.RED}✗ SOME TESTS FAILED")
        print(f"{Fore.RED}{'='*70}{Style.RESET_ALL}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())

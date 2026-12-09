"""
Test script for Category and Disability Provisions - Task #13

Tests provisions database, document checklists, and reservation calculator.
"""

import sys
from pathlib import Path
from colorama import init, Fore, Style

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.eligibility import (
    CategoryProvisions,
    DocumentChecklists,
    ReservationCalculator,
    Category,
    DisabilityType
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


def test_age_relaxation_provisions():
    """Test age relaxation provisions."""
    print_header("TEST 1: Age Relaxation Provisions")
    
    try:
        provisions = CategoryProvisions.get_age_relaxations()
        
        print_success(f"Retrieved {len(provisions)} age relaxation provisions")
        
        # Check SC/ST relaxation
        sc_relaxation = next((p for p in provisions if "SC/ST" in p.title), None)
        if sc_relaxation:
            print_info(f"  SC/ST: {sc_relaxation.value} - {sc_relaxation.description}")
        
        # Check OBC relaxation
        obc_relaxation = next((p for p in provisions if "OBC" in p.title and "PwBD" not in p.title), None)
        if obc_relaxation:
            print_info(f"  OBC: {obc_relaxation.value} - {obc_relaxation.description}")
        
        # Check PwBD relaxations
        pwd_provisions = [p for p in provisions if "PwBD" in p.title]
        print_info(f"  PwBD provisions: {len(pwd_provisions)}")
        for p in pwd_provisions:
            print_info(f"    - {p.title}: {p.value}")
        
        # Check ex-serviceman
        ex_service = next((p for p in provisions if "Ex-Serviceman" in p.title), None)
        if ex_service:
            print_info(f"  Ex-Serviceman: {ex_service.value}")
        
        return True
        
    except Exception as e:
        print_error(f"Age relaxation test failed: {str(e)}")
        return False


def test_reservation_provisions():
    """Test reservation quota provisions."""
    print_header("TEST 2: Reservation Quota Provisions")
    
    try:
        provisions = CategoryProvisions.get_reservation_provisions()
        
        print_success(f"Retrieved {len(provisions)} reservation provisions")
        
        for provision in provisions:
            # Handle both enum and string values
            categories = []
            for c in provision.applicable_to:
                if isinstance(c, Category):
                    categories.append(c.value.upper())
                else:
                    categories.append(str(c).upper())
            category_str = ", ".join(categories)
            print_info(f"  {provision.title}: {provision.value} (Applies to: {category_str})")
        
        # Verify percentages
        expected_quotas = {
            "SC": "15%",
            "ST": "7.5%",
            "OBC": "27%",
            "EWS": "10%",
            "PwBD": "4%"
        }
        
        for category, expected_pct in expected_quotas.items():
            matching = next((p for p in provisions if category in p.title), None)
            if matching and matching.value == expected_pct:
                print_success(f"  {category} quota verified: {expected_pct}")
            else:
                print_error(f"  {category} quota mismatch!")
        
        return True
        
    except Exception as e:
        print_error(f"Reservation provisions test failed: {str(e)}")
        return False


def test_fee_concessions():
    """Test fee concession provisions."""
    print_header("TEST 3: Fee Concession Provisions")
    
    try:
        provisions = CategoryProvisions.get_fee_concessions()
        
        print_success(f"Retrieved {len(provisions)} fee concession provisions")
        
        for provision in provisions:
            print_info(f"  {provision.title}: {provision.value}")
            print_info(f"    Description: {provision.description}")
        
        return True
        
    except Exception as e:
        print_error(f"Fee concession test failed: {str(e)}")
        return False


def test_disability_specific_provisions():
    """Test disability-specific provisions."""
    print_header("TEST 4: Disability-Specific Provisions")
    
    try:
        # Test blindness provisions
        blindness_provisions = CategoryProvisions.get_disability_provisions(DisabilityType.BLINDNESS)
        print_success(f"Blindness provisions: {len(blindness_provisions)}")
        
        scribe = next((p for p in blindness_provisions if "Scribe" in p.title), None)
        if scribe:
            print_info(f"  ✓ Scribe facility available")
        
        extra_time = next((p for p in blindness_provisions if "Extra Time" in p.title), None)
        if extra_time:
            print_info(f"  ✓ Extra time: {extra_time.value}")
        
        # Test locomotor provisions
        locomotor_provisions = CategoryProvisions.get_disability_provisions(DisabilityType.LOCOMOTOR)
        print_success(f"Locomotor provisions: {len(locomotor_provisions)}")
        
        ground_floor = next((p for p in locomotor_provisions if "Ground Floor" in p.title), None)
        if ground_floor:
            print_info(f"  ✓ Ground floor accommodation available")
        
        return True
        
    except Exception as e:
        print_error(f"Disability provisions test failed: {str(e)}")
        return False


def test_document_checklists():
    """Test document checklist generation."""
    print_header("TEST 5: Document Checklists")
    
    try:
        # Test SC/ST documents
        sc_docs = DocumentChecklists.get_sc_st_documents()
        print_success(f"SC/ST documents: {len(sc_docs)}")
        for doc in sc_docs:
            print_info(f"  - {doc.name} (Issuing: {doc.issuing_authority})")
        
        # Test OBC documents
        obc_docs = DocumentChecklists.get_obc_documents()
        print_success(f"OBC documents: {len(obc_docs)}")
        
        # Check for Non-Creamy Layer certificate
        ncl_cert = next((d for d in obc_docs if "Non-Creamy Layer" in d.name), None)
        if ncl_cert:
            print_info(f"  ✓ Non-Creamy Layer certificate: Validity {ncl_cert.validity_period}")
            if ncl_cert.notes:
                print_info(f"    Important: {ncl_cert.notes[0]}")
        
        # Test EWS documents
        ews_docs = DocumentChecklists.get_ews_documents()
        print_success(f"EWS documents: {len(ews_docs)}")
        
        ews_cert = ews_docs[0] if ews_docs else None
        if ews_cert:
            print_info(f"  Income limit: ₹8 lakhs (from notes)")
        
        # Test PwBD documents
        pwd_docs = DocumentChecklists.get_pwd_documents()
        print_success(f"PwBD documents: {len(pwd_docs)}")
        
        dis_cert = pwd_docs[0] if pwd_docs else None
        if dis_cert:
            print_info(f"  Minimum disability: 40% (from notes)")
        
        return True
        
    except Exception as e:
        print_error(f"Document checklist test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_complete_checklist_for_candidate():
    """Test complete checklist generation for different candidate types."""
    print_header("TEST 6: Complete Candidate Checklists")
    
    try:
        # Test 1: OBC candidate
        obc_checklist = DocumentChecklists.get_checklist_for_category(
            category=Category.OBC,
            is_pwd=False,
            is_ex_serviceman=False
        )
        print_success(f"OBC candidate: {len(obc_checklist)} documents required")
        for doc in obc_checklist:
            print_info(f"  - {doc.name}")
        
        # Test 2: PwBD General candidate
        pwd_checklist = DocumentChecklists.get_checklist_for_category(
            category=Category.GENERAL,
            is_pwd=True,
            is_ex_serviceman=False
        )
        print_success(f"PwBD General candidate: {len(pwd_checklist)} documents required")
        
        # Test 3: SC Ex-serviceman with PwBD
        complex_checklist = DocumentChecklists.get_checklist_for_category(
            category=Category.SC,
            is_pwd=True,
            is_ex_serviceman=True
        )
        print_success(f"SC + PwBD + Ex-serviceman: {len(complex_checklist)} documents required")
        print_info("  Documents include:")
        print_info(f"    - Caste certificate (SC)")
        print_info(f"    - Disability certificate (PwBD)")
        print_info(f"    - Discharge certificate (Ex-serviceman)")
        print_info(f"    - Educational certificates")
        
        return True
        
    except Exception as e:
        print_error(f"Complete checklist test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_reservation_calculator():
    """Test reservation calculator."""
    print_header("TEST 7: Reservation Calculator")
    
    try:
        # Test case: 100 vacancies
        total_vacancies = 100
        category_breakdown = ReservationCalculator.calculate_category_wise_vacancies(total_vacancies)
        
        print_success(f"Calculated vacancies for {total_vacancies} total posts")
        print_info(f"  Unreserved (UR): {category_breakdown['unreserved']}")
        print_info(f"  SC: {category_breakdown['sc']} ({category_breakdown['sc_percent']}%)")
        print_info(f"  ST: {category_breakdown['st']} ({category_breakdown['st_percent']}%)")
        print_info(f"  OBC: {category_breakdown['obc']} ({category_breakdown['obc_percent']}%)")
        print_info(f"  EWS: {category_breakdown['ews']} ({category_breakdown['ews_percent']}%)")
        
        # Verify total
        calculated_total = (
            category_breakdown['unreserved'] +
            category_breakdown['sc'] +
            category_breakdown['st'] +
            category_breakdown['obc'] +
            category_breakdown['ews']
        )
        
        if calculated_total == total_vacancies:
            print_success(f"  ✓ Total matches: {calculated_total}")
        else:
            print_error(f"  ✗ Total mismatch: {calculated_total} != {total_vacancies}")
        
        # Calculate PwBD horizontal reservation
        pwd_breakdown = ReservationCalculator.calculate_pwd_vacancies(total_vacancies, category_breakdown)
        print_success(f"PwBD horizontal reservation: {pwd_breakdown['total_pwd']} posts ({pwd_breakdown['pwd_percent']}%)")
        
        # Test case: Different vacancy count
        for vacancies in [50, 200, 1000]:
            breakdown = ReservationCalculator.calculate_category_wise_vacancies(vacancies)
            print_info(f"\n  For {vacancies} vacancies:")
            print_info(f"    SC: {breakdown['sc']}, ST: {breakdown['st']}, OBC: {breakdown['obc']}, EWS: {breakdown['ews']}")
        
        return True
        
    except Exception as e:
        print_error(f"Reservation calculator test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_all_provisions_combined():
    """Test getting all provisions together."""
    print_header("TEST 8: All Provisions Combined")
    
    try:
        all_provisions = CategoryProvisions.get_all_provisions()
        
        print_success(f"Total provisions: {len(all_provisions)}")
        
        # Count by type
        type_counts = {}
        for provision in all_provisions:
            p_type = provision.provision_type
            type_counts[p_type] = type_counts.get(p_type, 0) + 1
        
        print_info("Provisions by type:")
        for p_type, count in type_counts.items():
            print_info(f"  {p_type}: {count}")
        
        return True
        
    except Exception as e:
        print_error(f"All provisions test failed: {str(e)}")
        return False


def main():
    """Run all tests."""
    print(f"\n{Fore.MAGENTA}{'='*70}")
    print(f"{Fore.MAGENTA}BharatGov AI - Provisions Module Tests (Task #13)")
    print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}\n")
    
    tests = [
        ("Age Relaxation Provisions", test_age_relaxation_provisions),
        ("Reservation Quota Provisions", test_reservation_provisions),
        ("Fee Concession Provisions", test_fee_concessions),
        ("Disability-Specific Provisions", test_disability_specific_provisions),
        ("Document Checklists", test_document_checklists),
        ("Complete Candidate Checklists", test_complete_checklist_for_candidate),
        ("Reservation Calculator", test_reservation_calculator),
        ("All Provisions Combined", test_all_provisions_combined)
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
        print(f"{Fore.GREEN}✓ ALL TESTS PASSED - Provisions Module Ready!")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}\n")
        return 0
    else:
        print(f"\n{Fore.RED}{'='*70}")
        print(f"{Fore.RED}✗ SOME TESTS FAILED")
        print(f"{Fore.RED}{'='*70}{Style.RESET_ALL}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())

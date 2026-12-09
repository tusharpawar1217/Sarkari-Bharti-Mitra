"""
Test script for ML Evaluation Pipeline - Task #16

Tests RAG evaluation, eligibility evaluation, and system-wide metrics.
"""

import sys
from pathlib import Path
from datetime import date
from colorama import init, Fore, Style

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.evaluation import SystemEvaluator, RAGEvaluator, EligibilityEvaluator
from app.evaluation.metrics import calculate_precision_recall_f1, calculate_accuracy, calculate_confidence_calibration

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


def test_rag_evaluation():
    """Test RAG evaluation metrics."""
    print_header("TEST 1: RAG Evaluation")
    
    try:
        evaluator = RAGEvaluator()
        
        # Create test cases
        test_cases = [
            {
                "question": "What is the age limit for UPSC Civil Services?",
                "predicted_answer": "The age limit is 21-32 years for general category",
                "ground_truth_answer": "Age limit is 21-32 years for general candidates",
                "retrieved_context": ["Age limit: 21-32 years", "General category: no relaxation"],
                "predicted_citations": ["Section 2.1"],
                "ground_truth_citations": ["Section 2.1"]
            },
            {
                "question": "What relaxation is available for OBC candidates?",
                "predicted_answer": "OBC candidates get 3 years age relaxation",
                "ground_truth_answer": "3 years age relaxation for OBC Non-Creamy Layer",
                "retrieved_context": ["OBC: 3 years relaxation", "Non-Creamy Layer certificate required"],
                "predicted_citations": ["Section 2.2"],
                "ground_truth_citations": ["Section 2.2"]
            },
            {
                "question": "How many vacancies are there?",
                "predicted_answer": "There are 1000 vacancies",
                "ground_truth_answer": "Total 1000 vacancies announced",
                "retrieved_context": ["Total vacancies: 1000", "Various categories"],
                "predicted_citations": ["Section 1.1"],
                "ground_truth_citations": ["Section 1.1"]
            },
            {
                "question": "What is the application fee?",
                "predicted_answer": "Application fee is ₹100 for general candidates",
                "ground_truth_answer": "Fee is ₹100 for general and OBC candidates",
                "retrieved_context": ["Fee: ₹100 (General/OBC)", "SC/ST: Exempt"],
                "predicted_citations": ["Section 3.1"],
                "ground_truth_citations": ["Section 3.1"]
            },
            {
                "question": "What documents are required?",
                "predicted_answer": "Educational certificates, age proof, and category certificate are required",
                "ground_truth_answer": "Required documents: educational certificates, age proof, category certificate",
                "retrieved_context": ["Documents: certificates", "Age proof mandatory"],
                "predicted_citations": ["Section 4.1"],
                "ground_truth_citations": ["Section 4.1", "Section 4.2"]
            }
        ]
        
        print_info(f"Running RAG evaluation on {len(test_cases)} test cases...")
        
        # Evaluate
        metrics = evaluator.evaluate_batch(test_cases)
        
        print_success(f"RAG Evaluation Complete")
        print_info(f"  Accuracy: {metrics.accuracy:.2%}")
        print_info(f"  Precision: {metrics.precision:.2%}")
        print_info(f"  Recall: {metrics.recall:.2%}")
        print_info(f"  F1 Score: {metrics.f1_score:.2%}")
        print_info(f"  Answer Relevance: {metrics.answer_relevance:.2%}")
        print_info(f"  Citation Precision: {metrics.citation_precision:.2%}")
        print_info(f"  Groundedness: {metrics.groundedness:.2%}")
        print_info(f"  Avg Response Time: {metrics.response_time_ms:.2f}ms")
        
        # Check if accuracy is reasonable
        if metrics.accuracy >= 0.6:  # 60% threshold
            print_success(f"✓ RAG accuracy meets threshold (≥60%)")
            return True
        else:
            print_error(f"✗ RAG accuracy below threshold: {metrics.accuracy:.2%}")
            return False
        
    except Exception as e:
        print_error(f"RAG evaluation test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_eligibility_evaluation():
    """Test eligibility evaluation metrics."""
    print_header("TEST 2: Eligibility Evaluation")
    
    try:
        evaluator = EligibilityEvaluator()
        
        # Create test cases
        test_cases = [
            # True Positives (Correctly identified as eligible)
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.95, "is_edge_case": False},
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.90, "is_edge_case": False},
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.88, "is_edge_case": False},
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.92, "is_edge_case": False},
            
            # True Negatives (Correctly identified as not eligible)
            {"predicted_eligible": False, "ground_truth_eligible": False, "predicted_confidence": 0.85, "is_edge_case": False},
            {"predicted_eligible": False, "ground_truth_eligible": False, "predicted_confidence": 0.90, "is_edge_case": False},
            {"predicted_eligible": False, "ground_truth_eligible": False, "predicted_confidence": 0.88, "is_edge_case": False},
            
            # False Positive (Incorrectly said eligible)
            {"predicted_eligible": True, "ground_truth_eligible": False, "predicted_confidence": 0.65, "is_edge_case": False},
            
            # False Negative (Incorrectly said not eligible)
            {"predicted_eligible": False, "ground_truth_eligible": True, "predicted_confidence": 0.60, "is_edge_case": False},
            
            # Edge cases
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.80, "is_edge_case": True},
            {"predicted_eligible": False, "ground_truth_eligible": False, "predicted_confidence": 0.75, "is_edge_case": True},
        ]
        
        print_info(f"Running eligibility evaluation on {len(test_cases)} test cases...")
        
        # Evaluate
        metrics = evaluator.evaluate_batch(test_cases)
        
        print_success(f"Eligibility Evaluation Complete")
        print_info(f"  Accuracy: {metrics.accuracy:.2%}")
        print_info(f"  Precision: {metrics.precision:.2%}")
        print_info(f"  Recall: {metrics.recall:.2%}")
        print_info(f"  F1 Score: {metrics.f1_score:.2%}")
        print_info(f"  True Positive Rate: {metrics.true_positive_rate:.2%}")
        print_info(f"  True Negative Rate: {metrics.true_negative_rate:.2%}")
        print_info(f"  False Positive Rate: {metrics.false_positive_rate:.2%}")
        print_info(f"  Confidence MAE: {metrics.confidence_mae:.4f}")
        print_info(f"  Edge Case Accuracy: {metrics.edge_case_accuracy:.2%}")
        
        # Check if accuracy is reasonable
        if metrics.accuracy >= 0.80:  # 80% threshold
            print_success(f"✓ Eligibility accuracy meets threshold (≥80%)")
            return True
        else:
            print_error(f"✗ Eligibility accuracy below threshold: {metrics.accuracy:.2%}")
            return False
        
    except Exception as e:
        print_error(f"Eligibility evaluation test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_full_system_evaluation():
    """Test full system evaluation."""
    print_header("TEST 3: Full System Evaluation")
    
    try:
        evaluator = SystemEvaluator()
        
        # RAG test cases
        rag_test_cases = [
            {
                "question": "What is the age limit?",
                "predicted_answer": "21-32 years for general category",
                "ground_truth_answer": "Age limit is 21-32 years",
                "retrieved_context": ["Age: 21-32"],
                "predicted_citations": ["Sec 2"],
                "ground_truth_citations": ["Sec 2"]
            },
            {
                "question": "What is the fee?",
                "predicted_answer": "₹100 for general candidates",
                "ground_truth_answer": "Application fee is ₹100",
                "retrieved_context": ["Fee: ₹100"],
                "predicted_citations": ["Sec 3"],
                "ground_truth_citations": ["Sec 3"]
            }
        ]
        
        # Eligibility test cases
        eligibility_test_cases = [
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.95},
            {"predicted_eligible": False, "ground_truth_eligible": False, "predicted_confidence": 0.90},
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.88},
        ]
        
        print_info(f"Evaluating full system...")
        print_info(f"  RAG test cases: {len(rag_test_cases)}")
        print_info(f"  Eligibility test cases: {len(eligibility_test_cases)}")
        
        # Evaluate
        results = evaluator.evaluate_full_system(rag_test_cases, eligibility_test_cases)
        
        print_success(f"Full System Evaluation Complete")
        print_info(f"  Overall Accuracy: {results['summary']['overall_accuracy']:.2%}")
        print_info(f"  RAG Accuracy: {results['summary']['rag_accuracy']:.2%}")
        print_info(f"  Eligibility Accuracy: {results['summary']['eligibility_accuracy']:.2%}")
        
        return True
        
    except Exception as e:
        print_error(f"Full system evaluation test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_metric_calculations():
    """Test individual metric calculations."""
    print_header("TEST 4: Metric Calculations")
    
    try:
        # Test precision, recall, F1
        precision, recall, f1 = calculate_precision_recall_f1(
            true_positives=8,
            false_positives=2,
            false_negatives=1
        )
        
        print_success(f"Precision/Recall/F1 calculation:")
        print_info(f"  Precision: {precision:.2%} (expected: 80%)")
        print_info(f"  Recall: {recall:.2%} (expected: 88.89%)")
        print_info(f"  F1 Score: {f1:.2%}")
        
        # Test accuracy
        accuracy = calculate_accuracy(correct=85, total=100)
        print_success(f"Accuracy calculation: {accuracy:.2%} (expected: 85%)")
        
        # Test confidence calibration
        confidences = [0.9, 0.8, 0.7, 0.6, 0.5]
        outcomes = [True, True, True, False, False]
        mae = calculate_confidence_calibration(confidences, outcomes)
        print_success(f"Confidence calibration MAE: {mae:.4f}")
        
        return True
        
    except Exception as e:
        print_error(f"Metric calculations test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_edge_cases():
    """Test evaluation with edge cases."""
    print_header("TEST 5: Edge Case Handling")
    
    try:
        evaluator = EligibilityEvaluator()
        
        # Edge case scenarios
        edge_cases = [
            # Candidate exactly at age limit
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.75, "is_edge_case": True},
            # Candidate with multiple relaxations
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.80, "is_edge_case": True},
            # Borderline qualification
            {"predicted_eligible": False, "ground_truth_eligible": False, "predicted_confidence": 0.70, "is_edge_case": True},
            # Complex category scenario
            {"predicted_eligible": True, "ground_truth_eligible": True, "predicted_confidence": 0.85, "is_edge_case": True},
        ]
        
        print_info(f"Evaluating {len(edge_cases)} edge cases...")
        
        metrics = evaluator.evaluate_batch(edge_cases)
        
        print_success(f"Edge case evaluation complete")
        print_info(f"  Overall Accuracy: {metrics.accuracy:.2%}")
        print_info(f"  Edge Case Accuracy: {metrics.edge_case_accuracy:.2%}")
        print_info(f"  Precision: {metrics.precision:.2%}")
        print_info(f"  Recall: {metrics.recall:.2%}")
        
        if metrics.edge_case_accuracy >= 0.75:  # 75% threshold for edge cases
            print_success(f"✓ Edge case accuracy meets threshold (≥75%)")
            return True
        else:
            print_error(f"✗ Edge case accuracy below threshold: {metrics.edge_case_accuracy:.2%}")
            return False
        
    except Exception as e:
        print_error(f"Edge case test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print(f"\n{Fore.MAGENTA}{'='*70}")
    print(f"{Fore.MAGENTA}BharatGov AI - Evaluation Pipeline Tests (Task #16)")
    print(f"{Fore.MAGENTA}{'='*70}{Style.RESET_ALL}\n")
    
    tests = [
        ("RAG Evaluation", test_rag_evaluation),
        ("Eligibility Evaluation", test_eligibility_evaluation),
        ("Full System Evaluation", test_full_system_evaluation),
        ("Metric Calculations", test_metric_calculations),
        ("Edge Case Handling", test_edge_cases)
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
        print(f"{Fore.GREEN}✓ ALL TESTS PASSED - Evaluation Pipeline Ready!")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}\n")
        return 0
    else:
        print(f"\n{Fore.RED}{'='*70}")
        print(f"{Fore.RED}✗ SOME TESTS FAILED")
        print(f"{Fore.RED}{'='*70}{Style.RESET_ALL}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())

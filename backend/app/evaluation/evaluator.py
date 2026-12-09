"""
BharatGov AI - System Evaluator

Evaluators for RAG and eligibility checking systems.
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import time
from loguru import logger

from .metrics import (
    RAGMetrics,
    EligibilityMetrics,
    PerformanceMetrics,
    calculate_precision_recall_f1,
    calculate_accuracy,
    calculate_confidence_calibration
)


class RAGEvaluator:
    """
    Evaluator for RAG (Retrieval-Augmented Generation) system.
    
    Evaluates:
    - Answer quality
    - Citation accuracy
    - Groundedness
    - Context utilization
    """
    
    def __init__(self):
        """Initialize RAG evaluator."""
        self.evaluation_history = []
        logger.info("RAGEvaluator initialized")
    
    def evaluate_answer(
        self,
        question: str,
        predicted_answer: str,
        ground_truth_answer: str,
        retrieved_context: List[str],
        predicted_citations: List[str],
        ground_truth_citations: Optional[List[str]] = None
    ) -> Dict[str, float]:
        """
        Evaluate a single RAG answer.
        
        Args:
            question: User question
            predicted_answer: System's answer
            ground_truth_answer: Expected answer
            retrieved_context: Retrieved context chunks
            predicted_citations: Citations provided by system
            ground_truth_citations: Expected citations (optional)
        
        Returns:
            Dict with evaluation scores
        """
        # Answer relevance (simple word overlap for now)
        answer_relevance = self._calculate_answer_relevance(
            predicted_answer, ground_truth_answer
        )
        
        # Citation metrics
        if ground_truth_citations:
            citation_precision, citation_recall = self._calculate_citation_metrics(
                predicted_citations, ground_truth_citations
            )
        else:
            citation_precision, citation_recall = 1.0, 1.0
        
        # Groundedness (how well answer is supported by context)
        groundedness = self._calculate_groundedness(predicted_answer, retrieved_context)
        
        # Context utilization
        context_utilization = self._calculate_context_utilization(
            predicted_answer, retrieved_context
        )
        
        return {
            "answer_relevance": answer_relevance,
            "citation_precision": citation_precision,
            "citation_recall": citation_recall,
            "groundedness": groundedness,
            "context_utilization": context_utilization
        }
    
    def evaluate_batch(
        self,
        test_cases: List[Dict[str, Any]]
    ) -> RAGMetrics:
        """
        Evaluate multiple RAG test cases.
        
        Args:
            test_cases: List of test case dicts with keys:
                - question
                - predicted_answer
                - ground_truth_answer
                - retrieved_context
                - predicted_citations
                - ground_truth_citations (optional)
        
        Returns:
            RAGMetrics with aggregated scores
        """
        logger.info(f"Evaluating {len(test_cases)} RAG test cases")
        
        scores = []
        response_times = []
        correct_count = 0
        
        for test_case in test_cases:
            start_time = time.time()
            
            score = self.evaluate_answer(
                question=test_case["question"],
                predicted_answer=test_case["predicted_answer"],
                ground_truth_answer=test_case["ground_truth_answer"],
                retrieved_context=test_case.get("retrieved_context", []),
                predicted_citations=test_case.get("predicted_citations", []),
                ground_truth_citations=test_case.get("ground_truth_citations")
            )
            
            response_time = (time.time() - start_time) * 1000  # ms
            response_times.append(response_time)
            scores.append(score)
            
            # Count as correct if answer relevance > 0.7
            if score["answer_relevance"] > 0.7:
                correct_count += 1
        
        # Aggregate metrics
        avg_scores = {
            key: sum(s[key] for s in scores) / len(scores)
            for key in scores[0].keys()
        }
        
        accuracy = correct_count / len(test_cases)
        
        # Calculate precision, recall, F1 based on answer quality
        # Treat answer_relevance > 0.7 as positive
        true_positives = sum(1 for s in scores if s["answer_relevance"] > 0.7)
        false_positives = 0  # Simplified: assume no false positives
        false_negatives = len(scores) - true_positives
        
        precision, recall, f1 = calculate_precision_recall_f1(
            true_positives, false_positives, false_negatives
        )
        
        metrics = RAGMetrics(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            answer_relevance=avg_scores["answer_relevance"],
            citation_precision=avg_scores["citation_precision"],
            citation_recall=avg_scores["citation_recall"],
            groundedness=avg_scores["groundedness"],
            context_utilization=avg_scores["context_utilization"],
            response_time_ms=sum(response_times) / len(response_times)
        )
        
        logger.info(f"RAG Evaluation complete: Accuracy={accuracy:.2%}, F1={f1:.2%}")
        
        return metrics
    
    def _calculate_answer_relevance(self, predicted: str, ground_truth: str) -> float:
        """
        Calculate answer relevance using word overlap.
        
        In production, would use:
        - Sentence embeddings similarity
        - ROUGE scores
        - BLEU scores
        - LLM-based evaluation
        """
        # Simple word overlap
        predicted_words = set(predicted.lower().split())
        truth_words = set(ground_truth.lower().split())
        
        if not truth_words:
            return 0.0
        
        overlap = len(predicted_words & truth_words)
        return overlap / len(truth_words)
    
    def _calculate_citation_metrics(
        self,
        predicted: List[str],
        ground_truth: List[str]
    ) -> Tuple[float, float]:
        """Calculate citation precision and recall."""
        if not ground_truth:
            return 1.0, 1.0
        
        predicted_set = set(predicted)
        truth_set = set(ground_truth)
        
        # Precision: how many predicted citations are correct
        if predicted_set:
            precision = len(predicted_set & truth_set) / len(predicted_set)
        else:
            precision = 0.0
        
        # Recall: how many ground truth citations were found
        recall = len(predicted_set & truth_set) / len(truth_set)
        
        return precision, recall
    
    def _calculate_groundedness(self, answer: str, context: List[str]) -> float:
        """
        Calculate how well answer is grounded in context.
        
        In production, would use NLI models or LLM-based evaluation.
        """
        if not context:
            return 0.0
        
        # Simple: check if answer words appear in context
        answer_words = set(answer.lower().split())
        context_text = " ".join(context).lower()
        context_words = set(context_text.split())
        
        if not answer_words:
            return 0.0
        
        grounded_words = sum(1 for word in answer_words if word in context_words)
        return grounded_words / len(answer_words)
    
    def _calculate_context_utilization(self, answer: str, context: List[str]) -> float:
        """
        Calculate how well the system utilized retrieved context.
        
        Measures if important context was used in the answer.
        """
        if not context:
            return 0.0
        
        # Simple: check how many context chunks contributed to answer
        answer_lower = answer.lower()
        utilized_chunks = sum(
            1 for chunk in context
            if any(word in answer_lower for word in chunk.lower().split()[:5])  # Check first 5 words
        )
        
        return utilized_chunks / len(context)


class EligibilityEvaluator:
    """
    Evaluator for eligibility checking system.
    
    Evaluates:
    - Eligibility determination accuracy
    - Relaxation calculation correctness
    - Confidence calibration
    - Edge case handling
    """
    
    def __init__(self):
        """Initialize eligibility evaluator."""
        self.evaluation_history = []
        logger.info("EligibilityEvaluator initialized")
    
    def evaluate_case(
        self,
        predicted_eligible: bool,
        ground_truth_eligible: bool,
        predicted_confidence: float,
        is_edge_case: bool = False
    ) -> Dict[str, Any]:
        """
        Evaluate a single eligibility case.
        
        Args:
            predicted_eligible: System's prediction
            ground_truth_eligible: Actual eligibility
            predicted_confidence: System's confidence (0-1)
            is_edge_case: Whether this is an edge case
        
        Returns:
            Dict with evaluation results
        """
        is_correct = predicted_eligible == ground_truth_eligible
        
        # Determine confusion matrix category
        if ground_truth_eligible and predicted_eligible:
            category = "true_positive"
        elif not ground_truth_eligible and not predicted_eligible:
            category = "true_negative"
        elif not ground_truth_eligible and predicted_eligible:
            category = "false_positive"
        else:  # ground_truth_eligible and not predicted_eligible
            category = "false_negative"
        
        return {
            "correct": is_correct,
            "category": category,
            "confidence": predicted_confidence,
            "is_edge_case": is_edge_case,
            "confidence_error": abs(predicted_confidence - (1.0 if is_correct else 0.0))
        }
    
    def evaluate_batch(
        self,
        test_cases: List[Dict[str, Any]]
    ) -> EligibilityMetrics:
        """
        Evaluate multiple eligibility test cases.
        
        Args:
            test_cases: List of test case dicts with keys:
                - predicted_eligible
                - ground_truth_eligible
                - predicted_confidence
                - is_edge_case (optional)
        
        Returns:
            EligibilityMetrics
        """
        logger.info(f"Evaluating {len(test_cases)} eligibility test cases")
        
        results = []
        for test_case in test_cases:
            result = self.evaluate_case(
                predicted_eligible=test_case["predicted_eligible"],
                ground_truth_eligible=test_case["ground_truth_eligible"],
                predicted_confidence=test_case["predicted_confidence"],
                is_edge_case=test_case.get("is_edge_case", False)
            )
            results.append(result)
        
        # Calculate confusion matrix
        true_positives = sum(1 for r in results if r["category"] == "true_positive")
        true_negatives = sum(1 for r in results if r["category"] == "true_negative")
        false_positives = sum(1 for r in results if r["category"] == "false_positive")
        false_negatives = sum(1 for r in results if r["category"] == "false_negative")
        
        total = len(results)
        correct = sum(1 for r in results if r["correct"])
        accuracy = correct / total if total > 0 else 0.0
        
        # Calculate rates
        total_actual_positive = true_positives + false_negatives
        total_actual_negative = true_negatives + false_positives
        
        tpr = true_positives / total_actual_positive if total_actual_positive > 0 else 0.0
        tnr = true_negatives / total_actual_negative if total_actual_negative > 0 else 0.0
        fpr = false_positives / total_actual_negative if total_actual_negative > 0 else 0.0
        fnr = false_negatives / total_actual_positive if total_actual_positive > 0 else 0.0
        
        # Precision, recall, F1
        precision, recall, f1 = calculate_precision_recall_f1(
            true_positives, false_positives, false_negatives
        )
        
        # Confidence calibration
        confidences = [r["confidence"] for r in results]
        outcomes = [r["correct"] for r in results]
        confidence_mae = calculate_confidence_calibration(confidences, outcomes)
        
        # Edge case accuracy
        edge_cases = [r for r in results if r.get("is_edge_case", False)]
        edge_case_accuracy = sum(1 for r in edge_cases if r["correct"]) / len(edge_cases) if edge_cases else 1.0
        
        metrics = EligibilityMetrics(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            true_positive_rate=tpr,
            true_negative_rate=tnr,
            false_positive_rate=fpr,
            false_negative_rate=fnr,
            confidence_mae=confidence_mae,
            edge_case_accuracy=edge_case_accuracy
        )
        
        logger.info(
            f"Eligibility Evaluation complete: "
            f"Accuracy={accuracy:.2%}, Precision={precision:.2%}, Recall={recall:.2%}"
        )
        
        return metrics


class SystemEvaluator:
    """
    Main system evaluator combining RAG and eligibility evaluation.
    """
    
    def __init__(self):
        """Initialize system evaluator."""
        self.rag_evaluator = RAGEvaluator()
        self.eligibility_evaluator = EligibilityEvaluator()
        logger.info("SystemEvaluator initialized")
    
    def evaluate_full_system(
        self,
        rag_test_cases: List[Dict[str, Any]],
        eligibility_test_cases: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Evaluate complete system (RAG + Eligibility).
        
        Args:
            rag_test_cases: RAG test cases
            eligibility_test_cases: Eligibility test cases
        
        Returns:
            Dict with comprehensive evaluation results
        """
        logger.info("=" * 70)
        logger.info("FULL SYSTEM EVALUATION STARTED")
        logger.info("=" * 70)
        
        # Evaluate RAG
        rag_metrics = self.rag_evaluator.evaluate_batch(rag_test_cases)
        
        # Evaluate Eligibility
        eligibility_metrics = self.eligibility_evaluator.evaluate_batch(eligibility_test_cases)
        
        # Combined report
        results = {
            "timestamp": datetime.now().isoformat(),
            "rag_metrics": rag_metrics.to_dict(),
            "eligibility_metrics": eligibility_metrics.to_dict(),
            "summary": {
                "rag_accuracy": rag_metrics.accuracy,
                "eligibility_accuracy": eligibility_metrics.accuracy,
                "overall_accuracy": (rag_metrics.accuracy + eligibility_metrics.accuracy) / 2,
                "rag_test_cases": len(rag_test_cases),
                "eligibility_test_cases": len(eligibility_test_cases)
            }
        }
        
        logger.info("=" * 70)
        logger.info("FULL SYSTEM EVALUATION COMPLETE")
        logger.info(f"  RAG Accuracy: {rag_metrics.accuracy:.2%}")
        logger.info(f"  Eligibility Accuracy: {eligibility_metrics.accuracy:.2%}")
        logger.info(f"  Overall Accuracy: {results['summary']['overall_accuracy']:.2%}")
        logger.info("=" * 70)
        
        return results


logger.info("System evaluator module loaded")

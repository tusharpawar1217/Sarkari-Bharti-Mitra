"""
BharatGov AI - Evaluation Metrics

Metrics for evaluating RAG and eligibility checking performance.
"""

from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel, Field
from dataclasses import dataclass
from enum import Enum
import statistics
from loguru import logger


class MetricType(str, Enum):
    """Types of evaluation metrics."""
    RAG = "rag"
    ELIGIBILITY = "eligibility"
    PERFORMANCE = "performance"


@dataclass
class EvaluationMetrics:
    """Base evaluation metrics."""
    accuracy: float  # 0.0 to 1.0
    precision: float
    recall: float
    f1_score: float
    
    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary."""
        return {
            "accuracy": self.accuracy,
            "precision": self.precision,
            "recall": self.recall,
            "f1_score": self.f1_score
        }
    
    def to_percentage_dict(self) -> Dict[str, str]:
        """Convert to percentage strings."""
        return {
            "accuracy": f"{self.accuracy * 100:.2f}%",
            "precision": f"{self.precision * 100:.2f}%",
            "recall": f"{self.recall * 100:.2f}%",
            "f1_score": f"{self.f1_score * 100:.2f}%"
        }


@dataclass
class RAGMetrics(EvaluationMetrics):
    """
    RAG-specific evaluation metrics.
    
    Evaluates:
    - Answer relevance
    - Citation accuracy
    - Groundedness (factual consistency)
    - Context utilization
    """
    answer_relevance: float  # How relevant is the answer to question
    citation_precision: float  # Precision of citations
    citation_recall: float  # Recall of citations
    groundedness: float  # How grounded is answer in context
    context_utilization: float  # How well context was used
    response_time_ms: float  # Average response time
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        base_dict = super().to_dict()
        base_dict.update({
            "answer_relevance": self.answer_relevance,
            "citation_precision": self.citation_precision,
            "citation_recall": self.citation_recall,
            "groundedness": self.groundedness,
            "context_utilization": self.context_utilization,
            "response_time_ms": self.response_time_ms
        })
        return base_dict


@dataclass
class EligibilityMetrics(EvaluationMetrics):
    """
    Eligibility checking evaluation metrics.
    
    Evaluates:
    - Eligibility determination accuracy
    - Relaxation calculation accuracy
    - Confidence calibration
    - Edge case handling
    """
    true_positive_rate: float  # Correctly identified eligible
    true_negative_rate: float  # Correctly identified not eligible
    false_positive_rate: float  # Incorrectly said eligible
    false_negative_rate: float  # Incorrectly said not eligible
    confidence_mae: float  # Mean absolute error in confidence
    edge_case_accuracy: float  # Accuracy on edge cases
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        base_dict = super().to_dict()
        base_dict.update({
            "true_positive_rate": self.true_positive_rate,
            "true_negative_rate": self.true_negative_rate,
            "false_positive_rate": self.false_positive_rate,
            "false_negative_rate": self.false_negative_rate,
            "confidence_mae": self.confidence_mae,
            "edge_case_accuracy": self.edge_case_accuracy
        })
        return base_dict


class PerformanceMetrics(BaseModel):
    """Performance and latency metrics."""
    avg_response_time_ms: float = Field(..., description="Average response time")
    p50_response_time_ms: float = Field(..., description="50th percentile")
    p95_response_time_ms: float = Field(..., description="95th percentile")
    p99_response_time_ms: float = Field(..., description="99th percentile")
    total_requests: int = Field(..., description="Total requests evaluated")
    
    @staticmethod
    def calculate_from_times(response_times: List[float]) -> 'PerformanceMetrics':
        """
        Calculate performance metrics from response times.
        
        Args:
            response_times: List of response times in milliseconds
        
        Returns:
            PerformanceMetrics
        """
        if not response_times:
            return PerformanceMetrics(
                avg_response_time_ms=0,
                p50_response_time_ms=0,
                p95_response_time_ms=0,
                p99_response_time_ms=0,
                total_requests=0
            )
        
        sorted_times = sorted(response_times)
        n = len(sorted_times)
        
        return PerformanceMetrics(
            avg_response_time_ms=statistics.mean(sorted_times),
            p50_response_time_ms=sorted_times[int(n * 0.50)],
            p95_response_time_ms=sorted_times[int(n * 0.95)] if n > 20 else sorted_times[-1],
            p99_response_time_ms=sorted_times[int(n * 0.99)] if n > 100 else sorted_times[-1],
            total_requests=n
        )


def calculate_precision_recall_f1(
    true_positives: int,
    false_positives: int,
    false_negatives: int
) -> Tuple[float, float, float]:
    """
    Calculate precision, recall, and F1 score.
    
    Args:
        true_positives: Number of true positives
        false_positives: Number of false positives
        false_negatives: Number of false negatives
    
    Returns:
        Tuple of (precision, recall, f1_score)
    """
    # Precision
    if true_positives + false_positives == 0:
        precision = 0.0
    else:
        precision = true_positives / (true_positives + false_positives)
    
    # Recall
    if true_positives + false_negatives == 0:
        recall = 0.0
    else:
        recall = true_positives / (true_positives + false_negatives)
    
    # F1 Score
    if precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * (precision * recall) / (precision + recall)
    
    return precision, recall, f1


def calculate_accuracy(correct: int, total: int) -> float:
    """
    Calculate accuracy.
    
    Args:
        correct: Number of correct predictions
        total: Total number of predictions
    
    Returns:
        Accuracy (0.0 to 1.0)
    """
    if total == 0:
        return 0.0
    return correct / total


def calculate_confidence_calibration(
    predicted_confidences: List[float],
    actual_outcomes: List[bool]
) -> float:
    """
    Calculate confidence calibration error.
    
    Measures how well predicted confidence matches actual accuracy.
    Lower is better (0.0 = perfect calibration).
    
    Args:
        predicted_confidences: List of confidence scores (0.0-1.0)
        actual_outcomes: List of boolean outcomes (True = correct)
    
    Returns:
        Mean absolute error between confidence and accuracy
    """
    if not predicted_confidences or len(predicted_confidences) != len(actual_outcomes):
        return 1.0  # Maximum error
    
    # Group by confidence bins
    bins = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    calibration_errors = []
    
    for i in range(len(bins) - 1):
        bin_low, bin_high = bins[i], bins[i + 1]
        
        # Find samples in this bin
        bin_indices = [
            j for j, conf in enumerate(predicted_confidences)
            if bin_low <= conf < bin_high
        ]
        
        if not bin_indices:
            continue
        
        # Average confidence in bin
        avg_confidence = statistics.mean([predicted_confidences[j] for j in bin_indices])
        
        # Actual accuracy in bin
        bin_outcomes = [actual_outcomes[j] for j in bin_indices]
        actual_accuracy = sum(bin_outcomes) / len(bin_outcomes)
        
        # Calibration error for this bin
        calibration_errors.append(abs(avg_confidence - actual_accuracy))
    
    if not calibration_errors:
        return 0.0
    
    return statistics.mean(calibration_errors)


logger.info("Evaluation metrics module loaded")

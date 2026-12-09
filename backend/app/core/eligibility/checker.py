"""
BharatGov AI - Eligibility Checker

Main eligibility checking engine with detailed reporting.
"""

from typing import List, Dict, Any, Optional
from datetime import date
from pydantic import BaseModel, Field
from loguru import logger

from .profile import CandidateProfile
from .rules import EligibilityRules


class EligibilityResult(BaseModel):
    """
    Detailed eligibility check result.
    
    Contains overall status, rule-wise breakdown, and recommendations.
    """
    candidate_name: str
    job_title: str
    job_code: Optional[str] = None
    
    # Overall status
    eligible: bool
    confidence: float = Field(..., ge=0, le=1, description="Confidence score (0-1)")
    
    # Rule-wise results
    rules_checked: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Recommendations and next steps
    recommendations: List[str] = Field(default_factory=list)
    missing_requirements: List[str] = Field(default_factory=list)
    
    # Metadata
    checked_at: str = Field(..., description="ISO timestamp of check")
    
    class Config:
        json_encoders = {
            date: lambda v: v.isoformat()
        }
    
    def get_summary(self) -> str:
        """Get human-readable summary."""
        status = "✓ ELIGIBLE" if self.eligible else "✗ NOT ELIGIBLE"
        summary = f"{status} - {self.candidate_name} for {self.job_title}\n\n"
        
        # Rule breakdown
        summary += "Rule-wise Breakdown:\n"
        for rule in self.rules_checked:
            rule_type = rule.get("rule_type", "unknown")
            rule_eligible = rule.get("eligible", False)
            rule_status = "✓" if rule_eligible else "✗"
            summary += f"  {rule_status} {rule_type.upper()}: "
            
            if not rule_eligible and "reason" in rule:
                summary += rule["reason"]
            else:
                summary += "Meets requirements"
            summary += "\n"
        
        # Missing requirements
        if self.missing_requirements:
            summary += "\nMissing Requirements:\n"
            for req in self.missing_requirements:
                summary += f"  • {req}\n"
        
        # Recommendations
        if self.recommendations:
            summary += "\nRecommendations:\n"
            for rec in self.recommendations:
                summary += f"  • {rec}\n"
        
        return summary


class EligibilityChecker:
    """
    Main eligibility checking engine.
    
    Checks candidate profiles against job requirements and generates
    detailed eligibility reports with recommendations.
    """
    
    def __init__(self):
        """Initialize eligibility checker."""
        logger.info("EligibilityChecker initialized")
    
    def check_eligibility(
        self,
        profile: CandidateProfile,
        rules: EligibilityRules
    ) -> EligibilityResult:
        """
        Check candidate eligibility against job rules.
        
        Args:
            profile: Candidate profile
            rules: Eligibility rules for the job
        
        Returns:
            Detailed eligibility result
        """
        # Run all rule checks
        check_results = rules.check_all(profile)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(profile, rules, check_results)
        
        # Identify missing requirements
        missing = self._identify_missing_requirements(check_results)
        
        # Calculate confidence
        confidence = self._calculate_confidence(check_results)
        
        result = EligibilityResult(
            candidate_name=profile.name,
            job_title=rules.job_title,
            job_code=rules.job_code,
            eligible=check_results["overall_eligible"],
            confidence=confidence,
            rules_checked=check_results["rules_checked"],
            recommendations=recommendations,
            missing_requirements=missing,
            checked_at=date.today().isoformat()
        )
        
        logger.info(
            f"Eligibility check complete: {profile.name} for {rules.job_title} - "
            f"{'ELIGIBLE' if result.eligible else 'NOT ELIGIBLE'} (confidence: {confidence:.2f})"
        )
        
        return result
    
    def check_multiple_jobs(
        self,
        profile: CandidateProfile,
        jobs_rules: List[EligibilityRules]
    ) -> List[EligibilityResult]:
        """
        Check candidate eligibility for multiple jobs.
        
        Args:
            profile: Candidate profile
            jobs_rules: List of eligibility rules for different jobs
        
        Returns:
            List of eligibility results sorted by eligibility and confidence
        """
        results = []
        
        for rules in jobs_rules:
            result = self.check_eligibility(profile, rules)
            results.append(result)
        
        # Sort by eligible (True first) then by confidence (descending)
        results.sort(key=lambda r: (r.eligible, r.confidence), reverse=True)
        
        logger.info(
            f"Checked {profile.name} against {len(jobs_rules)} jobs: "
            f"{sum(1 for r in results if r.eligible)} eligible"
        )
        
        return results
    
    def _generate_recommendations(
        self,
        profile: CandidateProfile,
        rules: EligibilityRules,
        check_results: Dict[str, Any]
    ) -> List[str]:
        """Generate personalized recommendations."""
        recommendations = []
        
        if check_results["overall_eligible"]:
            recommendations.append(
                f"You are eligible for {rules.job_title}. Proceed with application."
            )
            
            # Check if close to age limit
            age_check = next((r for r in check_results["rules_checked"] if r.get("rule_type") == "age"), None)
            if age_check and age_check.get("eligible"):
                age = age_check.get("age", 0)
                max_age = age_check.get("effective_max_age", 0)
                if max_age - age <= 2:
                    recommendations.append(
                        f"Note: You are close to the age limit ({age}/{max_age} years). Apply soon."
                    )
        
        else:
            # Provide specific guidance on what's missing
            for rule in check_results["rules_checked"]:
                if not rule.get("eligible"):
                    rule_type = rule.get("rule_type")
                    
                    if rule_type == "age":
                        age = rule.get("age", 0)
                        min_age = rule.get("min_age", 0)
                        max_age = rule.get("effective_max_age", 0)
                        
                        if age < min_age:
                            recommendations.append(
                                f"You will be eligible in {min_age - age} years when you turn {min_age}."
                            )
                        else:
                            recommendations.append(
                                "Age limit exceeded. Look for similar positions with higher age limits."
                            )
                    
                    elif rule_type == "qualification":
                        required_level = rule.get("required_level", "")
                        recommendations.append(
                            f"Complete {required_level} qualification to become eligible."
                        )
                    
                    elif rule_type == "experience":
                        min_years = rule.get("min_years", 0)
                        candidate_years = rule.get("candidate_years", 0)
                        gap = min_years - candidate_years
                        recommendations.append(
                            f"Gain {gap:.1f} more years of experience to meet requirements."
                        )
        
        # General recommendations based on profile
        if profile.category in ["sc", "st", "obc"] and not any("relaxation" in r.lower() for r in recommendations):
            recommendations.append(
                f"As a {profile.category.upper()} candidate, ensure you have valid caste certificate for relaxations."
            )
        
        if profile.is_pwd and profile.disability_percentage and profile.disability_percentage >= 40:
            recommendations.append(
                "You may be eligible for PwBD reserved posts with additional age relaxations."
            )
        
        return recommendations
    
    def _identify_missing_requirements(self, check_results: Dict[str, Any]) -> List[str]:
        """Identify what requirements are not met."""
        missing = []
        
        for rule in check_results["rules_checked"]:
            if not rule.get("eligible"):
                reason = rule.get("reason", "Requirement not met")
                missing.append(f"{rule.get('rule_type', 'unknown').upper()}: {reason}")
        
        return missing
    
    def _calculate_confidence(self, check_results: Dict[str, Any]) -> float:
        """
        Calculate confidence score based on how well requirements are met.
        
        Returns:
            Confidence score (0-1)
        """
        if not check_results["rules_checked"]:
            return 0.5  # Neutral if no rules
        
        # Base confidence on percentage of rules passed
        total_rules = len(check_results["rules_checked"])
        passed_rules = sum(1 for r in check_results["rules_checked"] if r.get("eligible", False))
        
        base_confidence = passed_rules / total_rules
        
        # Boost confidence if all critical rules (age, qualification) are met
        critical_rules = ["age", "qualification"]
        critical_passed = all(
            r.get("eligible", False)
            for r in check_results["rules_checked"]
            if r.get("rule_type") in critical_rules
        )
        
        if critical_passed:
            base_confidence = min(1.0, base_confidence + 0.1)
        
        # Reduce confidence if close to limits
        for rule in check_results["rules_checked"]:
            if rule.get("rule_type") == "age" and rule.get("eligible"):
                age = rule.get("age", 0)
                max_age = rule.get("effective_max_age", 0)
                if max_age - age <= 1:
                    base_confidence -= 0.05  # Close to age limit
        
        return max(0.0, min(1.0, base_confidence))

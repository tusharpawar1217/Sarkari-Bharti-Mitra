"""
BharatGov AI - Eligibility Rules Engine

Defines rules for age, qualification, category relaxations, and disability provisions.
"""

from typing import List, Optional, Dict, Any
from datetime import date
from pydantic import BaseModel, Field
from enum import Enum
from loguru import logger

from .profile import (
    CandidateProfile, Category, Gender, DisabilityType, 
    EducationLevel, Qualification
)


class RuleType(str, Enum):
    """Types of eligibility rules."""
    AGE = "age"
    QUALIFICATION = "qualification"
    EXPERIENCE = "experience"
    DOMICILE = "domicile"
    CATEGORY = "category"
    DISABILITY = "disability"


class AgeRelaxation(BaseModel):
    """Age relaxation for specific category."""
    category: Category
    years: int = Field(..., ge=0, description="Years of relaxation")
    description: str


class AgeRule(BaseModel):
    """
    Age eligibility rule.
    
    Defines minimum and maximum age with category-based relaxations.
    """
    min_age: int = Field(..., ge=18)
    max_age: int = Field(..., le=100)
    reference_date: Optional[date] = Field(None, description="Date to calculate age as of")
    relaxations: List[AgeRelaxation] = Field(default_factory=list)
    
    # Standard relaxations (can be overridden)
    @staticmethod
    def get_standard_relaxations() -> List[AgeRelaxation]:
        """
        Get standard age relaxations as per Indian government norms.
        
        Returns:
            List of standard age relaxations
        """
        return [
            AgeRelaxation(
                category=Category.SC,
                years=5,
                description="5 years relaxation for SC candidates"
            ),
            AgeRelaxation(
                category=Category.ST,
                years=5,
                description="5 years relaxation for ST candidates"
            ),
            AgeRelaxation(
                category=Category.OBC,
                years=3,
                description="3 years relaxation for OBC (Non-Creamy Layer) candidates"
            ),
        ]
    
    def get_relaxation_for_category(self, category: Category) -> int:
        """
        Get age relaxation years for category.
        
        Args:
            category: Candidate category
        
        Returns:
            Years of relaxation
        """
        for relaxation in self.relaxations:
            if relaxation.category == category:
                return relaxation.years
        return 0
    
    def get_effective_max_age(self, profile: CandidateProfile) -> int:
        """
        Get effective maximum age after applying relaxations.
        
        Args:
            profile: Candidate profile
        
        Returns:
            Effective maximum age
        """
        base_max = self.max_age
        
        # Category relaxation
        category_relaxation = self.get_relaxation_for_category(profile.category)
        
        # PwBD relaxation (10 years for general, 15 for OBC, 15 for SC/ST)
        pwd_relaxation = 0
        if profile.is_pwd and profile.disability_percentage and profile.disability_percentage >= 40:
            if profile.category == Category.GENERAL:
                pwd_relaxation = 10
            elif profile.category == Category.OBC:
                pwd_relaxation = 15
            elif profile.category in [Category.SC, Category.ST]:
                pwd_relaxation = 15
        
        # Ex-serviceman relaxation (3 years + length of service)
        ex_serviceman_relaxation = 0
        if profile.is_ex_serviceman:
            ex_serviceman_relaxation = 5  # Simplified: 3 years + avg 2 years service
        
        effective_max = base_max + category_relaxation + pwd_relaxation + ex_serviceman_relaxation
        
        return effective_max
    
    def check(self, profile: CandidateProfile) -> Dict[str, Any]:
        """
        Check if candidate meets age criteria.
        
        Args:
            profile: Candidate profile
        
        Returns:
            Dict with eligibility status and details
        """
        ref_date = self.reference_date or date.today()
        age = profile.calculate_age(ref_date)
        effective_max = self.get_effective_max_age(profile)
        
        eligible = self.min_age <= age <= effective_max
        
        result = {
            "eligible": eligible,
            "age": age,
            "min_age": self.min_age,
            "max_age": self.max_age,
            "effective_max_age": effective_max,
            "relaxation_applied": effective_max - self.max_age,
            "reference_date": ref_date.isoformat()
        }
        
        if not eligible:
            if age < self.min_age:
                result["reason"] = f"Age {age} is below minimum {self.min_age}"
            else:
                result["reason"] = f"Age {age} exceeds maximum {effective_max} (including relaxations)"
        
        return result


class QualificationRule(BaseModel):
    """
    Qualification eligibility rule.
    
    Defines required education level and field.
    """
    required_level: EducationLevel
    required_fields: List[str] = Field(default_factory=list, description="Required fields (empty = any field)")
    allow_higher: bool = Field(True, description="Allow higher qualifications")
    
    def check(self, profile: CandidateProfile) -> Dict[str, Any]:
        """
        Check if candidate meets qualification criteria.
        
        Args:
            profile: Candidate profile
        
        Returns:
            Dict with eligibility status and details
        """
        highest_qual = profile.get_highest_qualification()
        
        if not highest_qual:
            return {
                "eligible": False,
                "reason": "No qualifications found",
                "required_level": self.required_level if isinstance(self.required_level, str) else self.required_level.value
            }
        
        # Level order
        level_order = {
            EducationLevel.HIGH_SCHOOL: 1,
            EducationLevel.INTERMEDIATE: 2,
            EducationLevel.DIPLOMA: 3,
            EducationLevel.BACHELORS: 4,
            EducationLevel.MASTERS: 5,
            EducationLevel.DOCTORATE: 6
        }
        
        required_rank = level_order.get(self.required_level, 0)
        candidate_rank = level_order.get(highest_qual.level, 0)
        
        # Check level
        level_eligible = False
        if self.allow_higher:
            level_eligible = candidate_rank >= required_rank
        else:
            level_eligible = candidate_rank == required_rank
        
        if not level_eligible:
            return {
                "eligible": False,
                "reason": f"Required: {self.required_level if isinstance(self.required_level, str) else self.required_level.value}, Found: {highest_qual.level if isinstance(highest_qual.level, str) else highest_qual.level.value}",
                "required_level": self.required_level if isinstance(self.required_level, str) else self.required_level.value,
                "candidate_level": highest_qual.level if isinstance(highest_qual.level, str) else highest_qual.level.value
            }
        
        # Check field (if specified)
        if self.required_fields:
            field_match = any(
                profile.has_qualification_in_field(field)
                for field in self.required_fields
            )
            
            if not field_match:
                return {
                    "eligible": False,
                    "reason": f"Required field: {', '.join(self.required_fields)}, Found: {highest_qual.field}",
                    "required_fields": self.required_fields,
                    "candidate_field": highest_qual.field
                }
        
        return {
            "eligible": True,
            "required_level": self.required_level if isinstance(self.required_level, str) else self.required_level.value,
            "candidate_level": highest_qual.level if isinstance(highest_qual.level, str) else highest_qual.level.value,
            "candidate_field": highest_qual.field
        }


class ExperienceRule(BaseModel):
    """Work experience requirement."""
    min_years: float = Field(0.0, ge=0)
    max_years: Optional[float] = Field(None, ge=0)
    
    def check(self, profile: CandidateProfile) -> Dict[str, Any]:
        """Check experience eligibility."""
        exp = profile.work_experience_years
        
        if exp < self.min_years:
            return {
                "eligible": False,
                "reason": f"Experience {exp} years is below minimum {self.min_years} years",
                "min_years": self.min_years,
                "candidate_years": exp
            }
        
        if self.max_years is not None and exp > self.max_years:
            return {
                "eligible": False,
                "reason": f"Experience {exp} years exceeds maximum {self.max_years} years",
                "max_years": self.max_years,
                "candidate_years": exp
            }
        
        return {
            "eligible": True,
            "min_years": self.min_years,
            "max_years": self.max_years,
            "candidate_years": exp
        }


class DomicileRule(BaseModel):
    """Domicile/state requirement."""
    required_states: List[str] = Field(..., description="Required states (e.g., ['Maharashtra', 'All India'])")
    
    def check(self, profile: CandidateProfile) -> Dict[str, Any]:
        """Check domicile eligibility."""
        if not profile.domicile_state:
            return {
                "eligible": False,
                "reason": "Domicile state not specified",
                "required_states": self.required_states
            }
        
        # "All India" means no restriction
        if "All India" in self.required_states or "all india" in [s.lower() for s in self.required_states]:
            return {
                "eligible": True,
                "required_states": self.required_states,
                "candidate_state": profile.domicile_state
            }
        
        # Check if candidate's state is in required list
        state_match = any(
            profile.domicile_state.lower() == state.lower()
            for state in self.required_states
        )
        
        if not state_match:
            return {
                "eligible": False,
                "reason": f"Required states: {', '.join(self.required_states)}, Candidate: {profile.domicile_state}",
                "required_states": self.required_states,
                "candidate_state": profile.domicile_state
            }
        
        return {
            "eligible": True,
            "required_states": self.required_states,
            "candidate_state": profile.domicile_state
        }


class CategoryRule(BaseModel):
    """Category/reservation requirement."""
    allowed_categories: List[Category] = Field(..., description="Allowed categories")
    
    def check(self, profile: CandidateProfile) -> Dict[str, Any]:
        """Check category eligibility."""
        if profile.category not in self.allowed_categories:
            return {
                "eligible": False,
                "reason": f"Required categories: {[c.value for c in self.allowed_categories]}, Candidate: {profile.category.value}",
                "allowed_categories": [c.value for c in self.allowed_categories],
                "candidate_category": profile.category.value
            }
        
        return {
            "eligible": True,
            "allowed_categories": [c.value for c in self.allowed_categories],
            "candidate_category": profile.category.value
        }


class DisabilityRule(BaseModel):
    """Disability requirement (for reserved posts)."""
    required: bool = Field(False, description="Is disability required?")
    allowed_types: List[DisabilityType] = Field(default_factory=list, description="Allowed disability types")
    min_percentage: float = Field(40.0, ge=0, le=100, description="Minimum disability percentage")
    
    def check(self, profile: CandidateProfile) -> Dict[str, Any]:
        """Check disability eligibility."""
        if self.required and not profile.is_pwd:
            return {
                "eligible": False,
                "reason": "This post is reserved for Persons with Disabilities (PwBD)",
                "required": True,
                "candidate_pwd": False
            }
        
        if profile.is_pwd:
            # Check percentage
            if profile.disability_percentage and profile.disability_percentage < self.min_percentage:
                return {
                    "eligible": False,
                    "reason": f"Disability percentage {profile.disability_percentage}% is below minimum {self.min_percentage}%",
                    "min_percentage": self.min_percentage,
                    "candidate_percentage": profile.disability_percentage
                }
            
            # Check type (if specified)
            if self.allowed_types and profile.disability_type not in self.allowed_types:
                return {
                    "eligible": False,
                    "reason": f"Disability type {profile.disability_type.value} not in allowed types: {[t.value for t in self.allowed_types]}",
                    "allowed_types": [t.value for t in self.allowed_types],
                    "candidate_type": profile.disability_type.value
                }
        
        return {
            "eligible": True,
            "required": self.required,
            "candidate_pwd": profile.is_pwd,
            "candidate_type": profile.disability_type.value if profile.is_pwd else None
        }


class EligibilityRules(BaseModel):
    """
    Complete set of eligibility rules for a job/exam.
    
    Combines age, qualification, experience, and other requirements.
    """
    job_title: str
    job_code: Optional[str] = None
    
    # Rules
    age_rule: Optional[AgeRule] = None
    qualification_rule: Optional[QualificationRule] = None
    experience_rule: Optional[ExperienceRule] = None
    domicile_rule: Optional[DomicileRule] = None
    category_rule: Optional[CategoryRule] = None
    disability_rule: Optional[DisabilityRule] = None
    
    # Additional requirements
    gender_requirement: Optional[Gender] = Field(None, description="Gender requirement (None = any)")
    
    def check_all(self, profile: CandidateProfile) -> Dict[str, Any]:
        """
        Check all eligibility rules.
        
        Args:
            profile: Candidate profile
        
        Returns:
            Dict with overall eligibility and rule-wise results
        """
        results = {
            "overall_eligible": True,
            "job_title": self.job_title,
            "job_code": self.job_code,
            "candidate_name": profile.name,
            "rules_checked": []
        }
        
        # Check gender
        if self.gender_requirement and profile.gender != self.gender_requirement:
            results["overall_eligible"] = False
            results["rules_checked"].append({
                "rule_type": "gender",
                "eligible": False,
                "reason": f"Required: {self.gender_requirement.value}, Candidate: {profile.gender.value}"
            })
        else:
            results["rules_checked"].append({
                "rule_type": "gender",
                "eligible": True
            })
        
        # Check age
        if self.age_rule:
            age_result = self.age_rule.check(profile)
            age_result["rule_type"] = "age"
            results["rules_checked"].append(age_result)
            if not age_result["eligible"]:
                results["overall_eligible"] = False
        
        # Check qualification
        if self.qualification_rule:
            qual_result = self.qualification_rule.check(profile)
            qual_result["rule_type"] = "qualification"
            results["rules_checked"].append(qual_result)
            if not qual_result["eligible"]:
                results["overall_eligible"] = False
        
        # Check experience
        if self.experience_rule:
            exp_result = self.experience_rule.check(profile)
            exp_result["rule_type"] = "experience"
            results["rules_checked"].append(exp_result)
            if not exp_result["eligible"]:
                results["overall_eligible"] = False
        
        # Check domicile
        if self.domicile_rule:
            dom_result = self.domicile_rule.check(profile)
            dom_result["rule_type"] = "domicile"
            results["rules_checked"].append(dom_result)
            if not dom_result["eligible"]:
                results["overall_eligible"] = False
        
        # Check category
        if self.category_rule:
            cat_result = self.category_rule.check(profile)
            cat_result["rule_type"] = "category"
            results["rules_checked"].append(cat_result)
            if not cat_result["eligible"]:
                results["overall_eligible"] = False
        
        # Check disability
        if self.disability_rule:
            dis_result = self.disability_rule.check(profile)
            dis_result["rule_type"] = "disability"
            results["rules_checked"].append(dis_result)
            if not dis_result["eligible"]:
                results["overall_eligible"] = False
        
        logger.info(
            f"Eligibility check for {profile.name} on {self.job_title}: "
            f"{'ELIGIBLE' if results['overall_eligible'] else 'NOT ELIGIBLE'}"
        )
        
        return results

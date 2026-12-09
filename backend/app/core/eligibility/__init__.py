"""
BharatGov AI - Eligibility Module

Candidate profile management and eligibility checking engine.
"""

from .profile import (
    CandidateProfile,
    ProfileManager,
    Gender,
    Category,
    DisabilityType,
    EducationLevel,
    Qualification
)
from .checker import EligibilityChecker, EligibilityResult
from .rules import (
    EligibilityRules,
    AgeRule,
    QualificationRule,
    ExperienceRule,
    DomicileRule,
    CategoryRule,
    DisabilityRule,
    AgeRelaxation
)
from .provisions import (
    CategoryProvisions,
    DocumentChecklists,
    ReservationCalculator,
    Provision,
    DocumentRequirement,
    ProvisionType,
    DocumentType
)

__all__ = [
    # Profile
    "CandidateProfile",
    "ProfileManager",
    "Gender",
    "Category",
    "DisabilityType",
    "EducationLevel",
    "Qualification",
    # Checker
    "EligibilityChecker",
    "EligibilityResult",
    # Rules
    "EligibilityRules",
    "AgeRule",
    "QualificationRule",
    "ExperienceRule",
    "DomicileRule",
    "CategoryRule",
    "DisabilityRule",
    "AgeRelaxation",
    # Provisions
    "CategoryProvisions",
    "DocumentChecklists",
    "ReservationCalculator",
    "Provision",
    "DocumentRequirement",
    "ProvisionType",
    "DocumentType"
]

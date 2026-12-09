"""
BharatGov AI - Candidate Profile Management

Manages candidate profiles with demographic and qualification information.
"""

from typing import Optional, List, Dict
from datetime import date, datetime
from pydantic import BaseModel, Field, validator
from enum import Enum
from loguru import logger


class Gender(str, Enum):
    """Gender categories."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class Category(str, Enum):
    """Reservation categories as per Indian government standards."""
    GENERAL = "general"
    SC = "sc"  # Scheduled Caste
    ST = "st"  # Scheduled Tribe
    OBC = "obc"  # Other Backward Classes
    EWS = "ews"  # Economically Weaker Section


class DisabilityType(str, Enum):
    """Types of disabilities (PwBD - Persons with Benchmark Disabilities)."""
    NONE = "none"
    BLINDNESS = "blindness"  # Blindness and Low Vision
    HEARING = "hearing"  # Deaf and Hard of Hearing
    LOCOMOTOR = "locomotor"  # Locomotor Disability
    INTELLECTUAL = "intellectual"  # Intellectual Disability
    MENTAL = "mental"  # Mental Illness
    MULTIPLE = "multiple"  # Multiple Disabilities


class EducationLevel(str, Enum):
    """Education qualification levels."""
    HIGH_SCHOOL = "high_school"  # 10th
    INTERMEDIATE = "intermediate"  # 12th
    DIPLOMA = "diploma"
    BACHELORS = "bachelors"
    MASTERS = "masters"
    DOCTORATE = "doctorate"


class Qualification(BaseModel):
    """Educational qualification."""
    level: EducationLevel
    field: str = Field(..., description="Field of study (e.g., 'Engineering', 'Arts')")
    institution: Optional[str] = None
    year_of_completion: Optional[int] = None
    percentage: Optional[float] = Field(None, ge=0, le=100)
    
    class Config:
        use_enum_values = True


class CandidateProfile(BaseModel):
    """
    Candidate profile with demographic and qualification information.
    
    Used for eligibility checking against job requirements.
    """
    # Personal Information
    name: str = Field(..., min_length=1)
    date_of_birth: date = Field(..., description="Date of birth (YYYY-MM-DD)")
    gender: Gender
    category: Category
    
    # Disability Information
    is_pwd: bool = Field(False, description="Person with Disability")
    disability_type: DisabilityType = DisabilityType.NONE
    disability_percentage: Optional[float] = Field(None, ge=0, le=100)
    
    # Ex-Serviceman
    is_ex_serviceman: bool = False
    
    # Domicile
    domicile_state: Optional[str] = Field(None, description="State of domicile (e.g., 'Maharashtra')")
    
    # Education
    qualifications: List[Qualification] = Field(default_factory=list)
    
    # Experience (in years)
    work_experience_years: float = Field(0.0, ge=0)
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True
        json_encoders = {
            date: lambda v: v.isoformat(),
            datetime: lambda v: v.isoformat()
        }
    
    @validator('disability_percentage')
    def validate_disability_percentage(cls, v, values):
        """Validate disability percentage is set only if is_pwd is True."""
        if v is not None and not values.get('is_pwd', False):
            raise ValueError("disability_percentage can only be set if is_pwd is True")
        if values.get('is_pwd', False) and v is None:
            raise ValueError("disability_percentage is required when is_pwd is True")
        return v
    
    @validator('disability_type')
    def validate_disability_type(cls, v, values):
        """Validate disability type is set correctly."""
        if values.get('is_pwd', False) and v == DisabilityType.NONE:
            raise ValueError("disability_type must be specified when is_pwd is True")
        if not values.get('is_pwd', False) and v != DisabilityType.NONE:
            raise ValueError("disability_type should be 'none' when is_pwd is False")
        return v
    
    def calculate_age(self, reference_date: Optional[date] = None) -> int:
        """
        Calculate age in completed years as of reference date.
        
        Args:
            reference_date: Date to calculate age as of (defaults to today)
        
        Returns:
            Age in completed years
        """
        ref_date = reference_date or date.today()
        age = ref_date.year - self.date_of_birth.year
        
        # Adjust if birthday hasn't occurred yet this year
        if (ref_date.month, ref_date.day) < (self.date_of_birth.month, self.date_of_birth.day):
            age -= 1
        
        return age
    
    def get_highest_qualification(self) -> Optional[Qualification]:
        """
        Get highest educational qualification.
        
        Returns:
            Highest qualification or None
        """
        if not self.qualifications:
            return None
        
        # Order by education level
        level_order = {
            EducationLevel.HIGH_SCHOOL: 1,
            EducationLevel.INTERMEDIATE: 2,
            EducationLevel.DIPLOMA: 3,
            EducationLevel.BACHELORS: 4,
            EducationLevel.MASTERS: 5,
            EducationLevel.DOCTORATE: 6
        }
        
        return max(
            self.qualifications,
            key=lambda q: level_order.get(q.level, 0)
        )
    
    def has_qualification_in_field(self, field: str) -> bool:
        """
        Check if candidate has qualification in specific field.
        
        Args:
            field: Field name (case-insensitive)
        
        Returns:
            True if candidate has qualification in field
        """
        field_lower = field.lower()
        return any(
            field_lower in qual.field.lower()
            for qual in self.qualifications
        )


class ProfileManager:
    """
    Manages candidate profiles.
    
    Handles profile creation, validation, and retrieval.
    """
    
    def __init__(self):
        """Initialize profile manager."""
        self.profiles: Dict[str, CandidateProfile] = {}
        logger.info("ProfileManager initialized")
    
    def create_profile(self, profile_data: Dict) -> CandidateProfile:
        """
        Create and validate a candidate profile.
        
        Args:
            profile_data: Profile data dictionary
        
        Returns:
            Validated CandidateProfile
        
        Raises:
            ValidationError: If profile data is invalid
        """
        profile = CandidateProfile(**profile_data)
        self.profiles[profile.name] = profile
        
        logger.info(
            f"Created profile: {profile.name}, "
            f"Age: {profile.calculate_age()}, "
            f"Category: {profile.category}"
        )
        
        return profile
    
    def get_profile(self, name: str) -> Optional[CandidateProfile]:
        """
        Get profile by name.
        
        Args:
            name: Candidate name
        
        Returns:
            CandidateProfile or None
        """
        return self.profiles.get(name)
    
    def update_profile(self, name: str, updates: Dict) -> Optional[CandidateProfile]:
        """
        Update existing profile.
        
        Args:
            name: Candidate name
            updates: Fields to update
        
        Returns:
            Updated profile or None if not found
        """
        profile = self.profiles.get(name)
        if not profile:
            return None
        
        # Update fields
        profile_dict = profile.dict()
        profile_dict.update(updates)
        profile_dict['updated_at'] = datetime.utcnow()
        
        # Recreate profile with validation
        updated_profile = CandidateProfile(**profile_dict)
        self.profiles[name] = updated_profile
        
        logger.info(f"Updated profile: {name}")
        return updated_profile
    
    def delete_profile(self, name: str) -> bool:
        """
        Delete profile.
        
        Args:
            name: Candidate name
        
        Returns:
            True if deleted, False if not found
        """
        if name in self.profiles:
            del self.profiles[name]
            logger.info(f"Deleted profile: {name}")
            return True
        return False

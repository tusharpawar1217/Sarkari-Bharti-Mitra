"""
BharatGov AI - Authentication Schemas

Pydantic models for authentication and user management.
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, validator


# =============================================================================
# Authentication Schemas
# =============================================================================

class UserRegister(BaseModel):
    """User registration request."""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    full_name: str = Field(..., min_length=2, max_length=100)
    phone_number: Optional[str] = Field(None, pattern=r"^\+?[1-9]\d{9,14}$")

    @validator('phone_number', pre=True)
    def empty_phone_to_none(cls, v):
        if isinstance(v, str) and not v.strip():
            return None
        return v
    
    @validator('password')
    def validate_password(cls, v):
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one digit')
        if not any(char.isupper() for char in v):
            raise ValueError('Password must contain at least one uppercase letter')
        return v


class UserLogin(BaseModel):
    """User login request."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 1800  # 30 minutes in seconds


class RefreshTokenRequest(BaseModel):
    """Refresh token request."""
    refresh_token: str


class PasswordChange(BaseModel):
    """Password change request."""
    old_password: str
    new_password: str = Field(..., min_length=8)


# =============================================================================
# User Profile Schemas
# =============================================================================

class UserProfileCreate(BaseModel):
    """Create or update user profile."""
    date_of_birth: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    gender: Optional[str] = Field(None, pattern=r"^(male|female|other)$")
    category: Optional[str] = Field(None, pattern=r"^(general|sc|st|obc|ews)$")
    
    highest_qualification: Optional[str] = None
    degree_name: Optional[str] = None
    specialization: Optional[str] = None
    percentage: Optional[float] = Field(None, ge=0, le=100)
    passing_year: Optional[int] = Field(None, ge=1950, le=2030)
    university: Optional[str] = None
    
    additional_qualifications: Optional[List[dict]] = None
    
    total_experience_years: Optional[float] = Field(None, ge=0)
    current_organization: Optional[str] = None
    
    is_pwd: bool = False
    disability_type: Optional[str] = None
    disability_percentage: Optional[float] = Field(None, ge=0, le=100)
    
    is_ex_serviceman: bool = False
    service_years: Optional[float] = Field(None, ge=0)
    
    state: Optional[str] = None
    city: Optional[str] = None
    preferred_locations: Optional[List[str]] = None
    
    aadhar_number: Optional[str] = Field(None, pattern=r"^\d{12}$")
    pan_number: Optional[str] = Field(None, pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$")

    @validator(
        'date_of_birth', 'gender', 'category', 'highest_qualification',
        'degree_name', 'specialization', 'university', 'current_organization',
        'disability_type', 'state', 'city', 'aadhar_number', 'pan_number',
        pre=True
    )
    def empty_str_to_none(cls, v):
        if isinstance(v, str) and not v.strip():
            return None
        return v


class UserProfileResponse(UserProfileCreate):
    """User profile response."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# =============================================================================
# User Document Schemas
# =============================================================================

class UserDocumentResponse(BaseModel):
    """User document response."""
    id: int
    user_id: int
    document_type: str
    document_name: str
    file_size_bytes: int
    mime_type: str
    is_verified: bool
    verified_at: Optional[datetime] = None
    extracted_data: Optional[dict] = None
    uploaded_at: datetime
    
    class Config:
        from_attributes = True


# =============================================================================
# User Schemas
# =============================================================================

class UserResponse(BaseModel):
    """User response (public information)."""
    id: int
    email: EmailStr
    full_name: str
    phone_number: Optional[str]
    is_active: bool
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserWithProfileResponse(UserResponse):
    """User with profile information."""
    profile: Optional[UserProfileResponse] = None


class UserUpdateRequest(BaseModel):
    """Update user basic information."""
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    phone_number: Optional[str] = Field(None, pattern=r"^\+?[1-9]\d{9,14}$")

    @validator('phone_number', pre=True)
    def empty_phone_to_none(cls, v):
        if isinstance(v, str) and not v.strip():
            return None
        return v


# =============================================================================
# Saved Job Schemas
# =============================================================================

class SavedJobCreate(BaseModel):
    """Save a job."""
    document_id: str
    notes: Optional[str] = None


class SavedJobUpdate(BaseModel):
    """Update saved job."""
    is_applied: Optional[bool] = None
    application_date: Optional[datetime] = None
    application_number: Optional[str] = None
    eligibility_status: Optional[str] = None
    eligibility_data: Optional[dict] = None
    notes: Optional[str] = None


class SavedJobResponse(BaseModel):
    """Saved job response."""
    id: int
    user_id: int
    document_id: str
    is_applied: bool
    application_date: Optional[datetime]
    application_number: Optional[str]
    eligibility_status: Optional[str]
    eligibility_data: Optional[dict]
    notes: Optional[str]
    saved_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

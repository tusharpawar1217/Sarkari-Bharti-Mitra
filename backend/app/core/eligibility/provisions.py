"""
BharatGov AI - Category and Disability Provisions

Detailed provisions, relaxations, reservations, and document requirements
for SC/ST/OBC/EWS/PwBD categories as per Indian government standards.
"""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum
from loguru import logger

from .profile import Category, DisabilityType


class ProvisionType(str, Enum):
    """Types of provisions available."""
    AGE_RELAXATION = "age_relaxation"
    FEE_CONCESSION = "fee_concession"
    RESERVATION = "reservation"
    RELAXATION_IN_QUALIFICATION = "relaxation_in_qualification"
    SPECIAL_RECRUITMENT = "special_recruitment"
    ASSISTANCE = "assistance"


class DocumentType(str, Enum):
    """Required document types."""
    CASTE_CERTIFICATE = "caste_certificate"
    NON_CREAMY_LAYER = "non_creamy_layer"
    INCOME_CERTIFICATE = "income_certificate"
    DISABILITY_CERTIFICATE = "disability_certificate"
    DOMICILE_CERTIFICATE = "domicile_certificate"
    EX_SERVICEMAN_CERTIFICATE = "ex_serviceman_certificate"
    AGE_PROOF = "age_proof"
    EDUCATIONAL_CERTIFICATE = "educational_certificate"
    EXPERIENCE_CERTIFICATE = "experience_certificate"


class Provision(BaseModel):
    """
    A specific provision or benefit.
    """
    provision_type: ProvisionType
    title: str
    description: str
    applicable_to: List[Category] = Field(default_factory=list)
    value: Optional[str] = Field(None, description="Quantifiable value (e.g., '5 years', '50%')")
    conditions: List[str] = Field(default_factory=list, description="Conditions to avail this provision")
    
    class Config:
        use_enum_values = True


class DocumentRequirement(BaseModel):
    """
    Document requirement details.
    """
    document_type: DocumentType
    name: str
    description: str
    issuing_authority: str
    validity_period: Optional[str] = None
    mandatory_for: List[Category] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)
    
    class Config:
        use_enum_values = True


class CategoryProvisions:
    """
    Central provisions database for different categories.
    
    Contains standard provisions as per Indian government recruitment rules.
    """
    
    @staticmethod
    def get_age_relaxations() -> List[Provision]:
        """Get all age relaxation provisions."""
        return [
            Provision(
                provision_type=ProvisionType.AGE_RELAXATION,
                title="SC/ST Age Relaxation",
                description="5 years relaxation in upper age limit for SC/ST candidates",
                applicable_to=[Category.SC, Category.ST],
                value="5 years",
                conditions=[
                    "Valid caste certificate from competent authority required",
                    "Applicable in central government recruitments"
                ]
            ),
            Provision(
                provision_type=ProvisionType.AGE_RELAXATION,
                title="OBC (Non-Creamy Layer) Age Relaxation",
                description="3 years relaxation in upper age limit for OBC candidates",
                applicable_to=[Category.OBC],
                value="3 years",
                conditions=[
                    "Valid OBC certificate required",
                    "Non-Creamy Layer certificate mandatory",
                    "Certificate should not be older than 1 year for central government posts"
                ]
            ),
            Provision(
                provision_type=ProvisionType.AGE_RELAXATION,
                title="PwBD Age Relaxation - General",
                description="10 years relaxation for Persons with Benchmark Disabilities (General category)",
                applicable_to=[Category.GENERAL],
                value="10 years",
                conditions=[
                    "Disability certificate with minimum 40% disability",
                    "Issued by competent medical board"
                ]
            ),
            Provision(
                provision_type=ProvisionType.AGE_RELAXATION,
                title="PwBD Age Relaxation - OBC",
                description="13 years cumulative relaxation for PwBD OBC candidates (3 + 10 years)",
                applicable_to=[Category.OBC],
                value="13 years",
                conditions=[
                    "Disability certificate with minimum 40% disability",
                    "Valid OBC + Non-Creamy Layer certificates",
                    "Cumulative: 3 years OBC + 10 years PwBD"
                ]
            ),
            Provision(
                provision_type=ProvisionType.AGE_RELAXATION,
                title="PwBD Age Relaxation - SC/ST",
                description="15 years cumulative relaxation for PwBD SC/ST candidates (5 + 10 years)",
                applicable_to=[Category.SC, Category.ST],
                value="15 years",
                conditions=[
                    "Disability certificate with minimum 40% disability",
                    "Valid SC/ST caste certificate",
                    "Cumulative: 5 years SC/ST + 10 years PwBD"
                ]
            ),
            Provision(
                provision_type=ProvisionType.AGE_RELAXATION,
                title="Ex-Serviceman Age Relaxation",
                description="3 years + length of military service (maximum 5 years total)",
                applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                value="3 years + service",
                conditions=[
                    "Valid discharge certificate",
                    "Should have served in armed forces",
                    "Maximum total relaxation capped at 5 years"
                ]
            )
        ]
    
    @staticmethod
    def get_reservation_provisions() -> List[Provision]:
        """Get reservation quota provisions."""
        return [
            Provision(
                provision_type=ProvisionType.RESERVATION,
                title="SC Reservation",
                description="15% reservation in central government posts",
                applicable_to=[Category.SC],
                value="15%",
                conditions=[
                    "Applies to direct recruitment",
                    "Valid caste certificate mandatory"
                ]
            ),
            Provision(
                provision_type=ProvisionType.RESERVATION,
                title="ST Reservation",
                description="7.5% reservation in central government posts",
                applicable_to=[Category.ST],
                value="7.5%",
                conditions=[
                    "Applies to direct recruitment",
                    "Valid tribal certificate mandatory"
                ]
            ),
            Provision(
                provision_type=ProvisionType.RESERVATION,
                title="OBC Reservation",
                description="27% reservation for OBC (Non-Creamy Layer) in central government posts",
                applicable_to=[Category.OBC],
                value="27%",
                conditions=[
                    "Non-Creamy Layer certificate mandatory",
                    "Certificate should be valid as per recruitment notification"
                ]
            ),
            Provision(
                provision_type=ProvisionType.RESERVATION,
                title="EWS Reservation",
                description="10% reservation for Economically Weaker Section",
                applicable_to=[Category.EWS],
                value="10%",
                conditions=[
                    "Income certificate required",
                    "Annual family income should be less than ₹8 lakhs",
                    "Should not fall under SC/ST/OBC categories"
                ]
            ),
            Provision(
                provision_type=ProvisionType.RESERVATION,
                title="PwBD Horizontal Reservation",
                description="4% horizontal reservation for Persons with Benchmark Disabilities",
                applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                value="4%",
                conditions=[
                    "Minimum 40% disability",
                    "Post should be identified as suitable for PwBD",
                    "Horizontal reservation - applies across all vertical categories"
                ]
            )
        ]
    
    @staticmethod
    def get_fee_concessions() -> List[Provision]:
        """Get application fee concession provisions."""
        return [
            Provision(
                provision_type=ProvisionType.FEE_CONCESSION,
                title="SC/ST/PwBD Fee Exemption",
                description="Complete exemption from application/examination fees",
                applicable_to=[Category.SC, Category.ST],
                value="100%",
                conditions=[
                    "Valid certificate required",
                    "PwBD candidates also get complete fee exemption"
                ]
            ),
            Provision(
                provision_type=ProvisionType.FEE_CONCESSION,
                title="Female Candidates Fee Concession",
                description="Reduced or exempt fee for female candidates in many recruitments",
                applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                value="Varies by recruitment",
                conditions=[
                    "Check specific recruitment notification",
                    "May be complete exemption or reduced fee"
                ]
            )
        ]
    
    @staticmethod
    def get_disability_provisions(disability_type: DisabilityType) -> List[Provision]:
        """
        Get provisions specific to disability type.
        
        Args:
            disability_type: Type of disability
        
        Returns:
            List of applicable provisions
        """
        base_provisions = [
            Provision(
                provision_type=ProvisionType.AGE_RELAXATION,
                title="PwBD Age Relaxation",
                description="10-15 years age relaxation based on category",
                applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC],
                value="10-15 years",
                conditions=["Minimum 40% disability required"]
            ),
            Provision(
                provision_type=ProvisionType.RESERVATION,
                title="4% Horizontal Reservation",
                description="Horizontal reservation across all categories",
                applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                value="4%",
                conditions=["Post should be suitable for disability type"]
            ),
            Provision(
                provision_type=ProvisionType.FEE_CONCESSION,
                title="Complete Fee Exemption",
                description="Exemption from application and examination fees",
                applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                value="100%",
                conditions=[]
            )
        ]
        
        # Disability-specific provisions
        specific_provisions = {
            DisabilityType.BLINDNESS: [
                Provision(
                    provision_type=ProvisionType.ASSISTANCE,
                    title="Scribe Facility",
                    description="Provision of scribe/reader for examinations",
                    applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                    value="Available",
                    conditions=["Request in advance during application"]
                ),
                Provision(
                    provision_type=ProvisionType.ASSISTANCE,
                    title="Extra Time",
                    description="20 minutes extra time per hour of examination",
                    applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                    value="20 min/hour",
                    conditions=[]
                )
            ],
            DisabilityType.LOCOMOTOR: [
                Provision(
                    provision_type=ProvisionType.ASSISTANCE,
                    title="Scribe Facility",
                    description="Scribe facility for candidates with writing disability",
                    applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                    value="Available",
                    conditions=["Writing disability certified by medical board"]
                ),
                Provision(
                    provision_type=ProvisionType.ASSISTANCE,
                    title="Ground Floor Accommodation",
                    description="Ground floor posting/examination center",
                    applicable_to=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                    value="Available",
                    conditions=[]
                )
            ]
        }
        
        provisions = base_provisions.copy()
        if disability_type in specific_provisions:
            provisions.extend(specific_provisions[disability_type])
        
        return provisions
    
    @staticmethod
    def get_all_provisions() -> List[Provision]:
        """Get all provisions combined."""
        provisions = []
        provisions.extend(CategoryProvisions.get_age_relaxations())
        provisions.extend(CategoryProvisions.get_reservation_provisions())
        provisions.extend(CategoryProvisions.get_fee_concessions())
        return provisions


class DocumentChecklists:
    """
    Document requirement checklists for different categories.
    """
    
    @staticmethod
    def get_sc_st_documents() -> List[DocumentRequirement]:
        """Get documents required for SC/ST candidates."""
        return [
            DocumentRequirement(
                document_type=DocumentType.CASTE_CERTIFICATE,
                name="Caste Certificate (SC/ST)",
                description="Certificate issued by competent authority as per format prescribed",
                issuing_authority="District Magistrate / Sub-Divisional Magistrate / Tehsildar",
                validity_period="Permanent",
                mandatory_for=[Category.SC, Category.ST],
                notes=[
                    "Should mention candidate's caste",
                    "Should clearly state caste is in SC/ST list of the state",
                    "Format as per DOPT OM No. 36012/22/93-Estt.(SCT) dated 08.09.1993"
                ]
            ),
            DocumentRequirement(
                document_type=DocumentType.AGE_PROOF,
                name="Date of Birth Proof",
                description="Birth certificate or matriculation certificate",
                issuing_authority="Municipal Corporation / School Board",
                validity_period="Permanent",
                mandatory_for=[Category.SC, Category.ST],
                notes=["10th class certificate preferred"]
            ),
            DocumentRequirement(
                document_type=DocumentType.EDUCATIONAL_CERTIFICATE,
                name="Educational Qualification Certificates",
                description="Degree/diploma certificates and mark sheets",
                issuing_authority="University / Educational Board",
                validity_period="Permanent",
                mandatory_for=[Category.SC, Category.ST],
                notes=["All claimed qualifications must be supported"]
            )
        ]
    
    @staticmethod
    def get_obc_documents() -> List[DocumentRequirement]:
        """Get documents required for OBC candidates."""
        return [
            DocumentRequirement(
                document_type=DocumentType.CASTE_CERTIFICATE,
                name="OBC Caste Certificate",
                description="Certificate stating caste is in Central OBC list",
                issuing_authority="District Magistrate / Sub-Divisional Magistrate / Tehsildar",
                validity_period="Check specific recruitment rules",
                mandatory_for=[Category.OBC],
                notes=[
                    "Should mention caste name",
                    "Should state caste is in Central List of OBCs",
                    "Format as per DOPT OM No. 36033/1/2013-Estt.(Res.)"
                ]
            ),
            DocumentRequirement(
                document_type=DocumentType.NON_CREAMY_LAYER,
                name="Non-Creamy Layer Certificate",
                description="Certificate stating candidate does not belong to creamy layer",
                issuing_authority="District Magistrate / Sub-Divisional Magistrate / Tehsildar",
                validity_period="1 year for central government posts (issue date to last date of receipt of application)",
                mandatory_for=[Category.OBC],
                notes=[
                    "MUST be valid as on closing date of application",
                    "Should be issued in current financial year",
                    "Format as per DOPT OM No. 36033/1/2013-Estt.(Res.)",
                    "Previous financial year certificates NOT accepted"
                ]
            ),
            DocumentRequirement(
                document_type=DocumentType.AGE_PROOF,
                name="Date of Birth Proof",
                description="Birth certificate or matriculation certificate",
                issuing_authority="Municipal Corporation / School Board",
                validity_period="Permanent",
                mandatory_for=[Category.OBC],
                notes=[]
            )
        ]
    
    @staticmethod
    def get_ews_documents() -> List[DocumentRequirement]:
        """Get documents required for EWS candidates."""
        return [
            DocumentRequirement(
                document_type=DocumentType.INCOME_CERTIFICATE,
                name="EWS Certificate",
                description="Certificate for Economically Weaker Section",
                issuing_authority="District Magistrate / Sub-Divisional Magistrate / Tehsildar / Revenue Officer",
                validity_period="1 financial year",
                mandatory_for=[Category.EWS],
                notes=[
                    "Annual family income should be less than ₹8 lakhs",
                    "Should not own agricultural land of 5 acres or more",
                    "Should not own residential flat of 1000 sq. ft. or more",
                    "Should not own residential plot of 100 sq. yards or more (notified municipalities)",
                    "Should not own residential plot of 200 sq. yards or more (non-notified areas)",
                    "Format as per DOPT OM No. 36039/1/2019-Estt.(Res.)",
                    "Valid for the financial year in which issued"
                ]
            )
        ]
    
    @staticmethod
    def get_pwd_documents() -> List[DocumentRequirement]:
        """Get documents required for PwBD candidates."""
        return [
            DocumentRequirement(
                document_type=DocumentType.DISABILITY_CERTIFICATE,
                name="Disability Certificate",
                description="Certificate for Persons with Benchmark Disabilities",
                issuing_authority="Medical Board constituted by Central/State Government",
                validity_period="Permanent or as mentioned on certificate",
                mandatory_for=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                notes=[
                    "Should show minimum 40% disability",
                    "Should mention type of disability",
                    "Format as per Rights of Persons with Disabilities Act, 2016",
                    "Medical board should have minimum 3 members including Chief Medical Officer",
                    "Should be on letterhead of medical board"
                ]
            )
        ]
    
    @staticmethod
    def get_ex_serviceman_documents() -> List[DocumentRequirement]:
        """Get documents required for ex-serviceman."""
        return [
            DocumentRequirement(
                document_type=DocumentType.EX_SERVICEMAN_CERTIFICATE,
                name="Discharge Certificate",
                description="Certificate of discharge from armed forces",
                issuing_authority="Armed Forces / Record Office",
                validity_period="Permanent",
                mandatory_for=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                notes=[
                    "Should mention period of service",
                    "Should mention reason for discharge",
                    "Pension payment order if applicable"
                ]
            )
        ]
    
    @staticmethod
    def get_checklist_for_category(category: Category, is_pwd: bool = False, is_ex_serviceman: bool = False) -> List[DocumentRequirement]:
        """
        Get complete document checklist for a candidate.
        
        Args:
            category: Candidate category
            is_pwd: Is person with disability
            is_ex_serviceman: Is ex-serviceman
        
        Returns:
            Complete list of required documents
        """
        documents = []
        
        # Category-specific documents
        if category == Category.SC or category == Category.ST:
            documents.extend(DocumentChecklists.get_sc_st_documents())
        elif category == Category.OBC:
            documents.extend(DocumentChecklists.get_obc_documents())
        elif category == Category.EWS:
            documents.extend(DocumentChecklists.get_ews_documents())
        else:  # General
            documents.append(
                DocumentRequirement(
                    document_type=DocumentType.AGE_PROOF,
                    name="Date of Birth Proof",
                    description="Birth certificate or matriculation certificate",
                    issuing_authority="Municipal Corporation / School Board",
                    validity_period="Permanent",
                    mandatory_for=[Category.GENERAL],
                    notes=[]
                )
            )
        
        # PwBD documents
        if is_pwd:
            documents.extend(DocumentChecklists.get_pwd_documents())
        
        # Ex-serviceman documents
        if is_ex_serviceman:
            documents.extend(DocumentChecklists.get_ex_serviceman_documents())
        
        # Common documents
        documents.append(
            DocumentRequirement(
                document_type=DocumentType.EDUCATIONAL_CERTIFICATE,
                name="Educational Certificates",
                description="All claimed educational qualifications",
                issuing_authority="University / Board",
                validity_period="Permanent",
                mandatory_for=[Category.GENERAL, Category.SC, Category.ST, Category.OBC, Category.EWS],
                notes=["Degree, diploma, mark sheets"]
            )
        )
        
        return documents


class ReservationCalculator:
    """
    Calculate reservation quotas and available positions.
    """
    
    @staticmethod
    def calculate_category_wise_vacancies(total_vacancies: int) -> Dict[str, int]:
        """
        Calculate category-wise vacancies as per reservation rules.
        
        Args:
            total_vacancies: Total number of vacancies
        
        Returns:
            Dict with category-wise vacancy breakdown
        """
        # Standard central government reservation percentages
        sc_percent = 15.0
        st_percent = 7.5
        obc_percent = 27.0
        ews_percent = 10.0
        
        sc_vacancies = int(total_vacancies * sc_percent / 100)
        st_vacancies = int(total_vacancies * st_percent / 100)
        obc_vacancies = int(total_vacancies * obc_percent / 100)
        ews_vacancies = int(total_vacancies * ews_percent / 100)
        ur_vacancies = total_vacancies - (sc_vacancies + st_vacancies + obc_vacancies + ews_vacancies)
        
        return {
            "total": total_vacancies,
            "unreserved": ur_vacancies,
            "sc": sc_vacancies,
            "st": st_vacancies,
            "obc": obc_vacancies,
            "ews": ews_vacancies,
            "sc_percent": sc_percent,
            "st_percent": st_percent,
            "obc_percent": obc_percent,
            "ews_percent": ews_percent
        }
    
    @staticmethod
    def calculate_pwd_vacancies(total_vacancies: int, category_vacancies: Dict[str, int]) -> Dict[str, Any]:
        """
        Calculate PwBD horizontal reservation.
        
        Args:
            total_vacancies: Total vacancies
            category_vacancies: Category-wise breakdown
        
        Returns:
            Dict with PwBD vacancy details
        """
        pwd_percent = 4.0
        pwd_total = int(total_vacancies * pwd_percent / 100)
        
        # Distribute across categories proportionally
        pwd_distribution = {
            "total_pwd": pwd_total,
            "pwd_percent": pwd_percent,
            "category_wise": {
                "unreserved": int(pwd_total * 0.4),  # Approximate
                "sc": int(pwd_total * 0.15),
                "st": int(pwd_total * 0.075),
                "obc": int(pwd_total * 0.27),
                "ews": int(pwd_total * 0.1)
            }
        }
        
        return pwd_distribution


logger.info("Category and Disability Provisions module loaded")

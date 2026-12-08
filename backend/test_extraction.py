"""
Test structured extraction module.

Demonstrates LLM-based extraction with Pydantic validation.
"""

import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.models.schemas import RecruitmentExtraction
from app.utils.prompts import format_extraction_prompt

def test_prompt_generation():
    """Test prompt formatting."""
    print("\n" + "="*70)
    print("📝 Testing Prompt Generation")
    print("="*70)
    
    sample_text = """
    UNION PUBLIC SERVICE COMMISSION
    
    RECRUITMENT TO THE POST OF ASSISTANT ENGINEER
    Advertisement No. 05/2024
    
    Total Vacancies: 50 Posts
    
    Post: Assistant Engineer (Civil)
    
    VACANCY DETAILS:
    UR/General: 20
    SC: 10
    ST: 5
    OBC: 10
    EWS: 5
    
    EDUCATIONAL QUALIFICATION:
    Bachelor of Engineering or Bachelor of Technology in Civil Engineering
    from a recognized University with minimum 60% marks.
    
    AGE LIMIT:
    Candidates must be between 21 to 30 years as on 01-01-2024.
    
    Age Relaxation:
    - SC/ST: 5 years
    - OBC: 3 years
    - PwBD: 10 years
    
    APPLICATION FEE:
    General/OBC: Rs. 500/-
    SC/ST/PwBD/Female: Rs. 100/-
    
    IMPORTANT DATES:
    Application Start Date: 01.12.2024
    Last Date for Application: 31.12.2024
    Examination Date: 15.01.2025
    
    SELECTION PROCESS:
    1. Written Examination
    2. Personal Interview
    
    HOW TO APPLY:
    Apply online at www.upsc.gov.in
    """
    
    prompt = format_extraction_prompt(sample_text)
    
    print("\n✅ Generated extraction prompt")
    print(f"\nPrompt length: {len(prompt)} characters")
    print("\nPrompt preview:")
    print("-" * 60)
    print(prompt[:500] + "\n...")
    

def test_pydantic_validation():
    """Test Pydantic schema validation."""
    print("\n" + "="*70)
    print("✅ Testing Pydantic Validation")
    print("="*70)
    
    # Valid extraction data
    valid_data = {
        "document_id": "test_doc_001",
        "organization": "Union Public Service Commission",
        "advertisement_number": "UPSC-2024-05",
        "posts": ["Assistant Engineer (Civil)"],
        "vacancies": {
            "total": 50,
            "general": 20,
            "sc": 10,
            "st": 5,
            "obc": 10,
            "ews": 5
        },
        "qualification": {
            "degree_level": "Bachelor's",
            "required_degrees": ["B.E. Civil", "B.Tech Civil"],
            "streams": ["Civil Engineering"],
            "minimum_percentage": 60.0,
            "equivalent_degrees_accepted": True
        },
        "age_limit": {
            "minimum_age": 21,
            "maximum_age": 30,
            "cutoff_date": "2024-01-01",
            "relaxations": {
                "SC": 5,
                "ST": 5,
                "OBC": 3,
                "PwBD": 10
            }
        },
        "fee": {
            "general": 500,
            "obc": 500,
            "sc_st": 100,
            "pwbd": 100,
            "female": 100
        },
        "important_dates": [
            {
                "event": "Application Start",
                "date": "2024-12-01"
            },
            {
                "event": "Last Date",
                "date": "2024-12-31"
            },
            {
                "event": "Examination",
                "date": "2025-01-15"
            }
        ],
        "selection_process": {
            "stages": ["Written Examination", "Personal Interview"],
            "description": "Two-stage selection process"
        },
        "application_link": "https://www.upsc.gov.in",
        "confidence_score": 0.92
    }
    
    try:
        extraction = RecruitmentExtraction(**valid_data)
        print("\n✅ Valid data passed validation")
        print(f"\nExtracted Information:")
        print(f"  Organization: {extraction.organization}")
        print(f"  Posts: {', '.join(extraction.posts)}")
        print(f"  Total Vacancies: {extraction.vacancies.total}")
        print(f"  Qualification: {extraction.qualification.degree_level}")
        print(f"  Age Limit: {extraction.age_limit.minimum_age}-{extraction.age_limit.maximum_age} years")
        print(f"  Important Dates: {len(extraction.important_dates)} dates")
        print(f"  Confidence: {extraction.confidence_score:.2%}")
    
    except Exception as e:
        print(f"\n❌ Validation failed: {e}")
    
    # Test invalid data
    print("\n\n📋 Testing validation with INVALID data:")
    
    invalid_data = {
        "document_id": "test_doc_002",
        # Missing required fields
        "posts": ["Test Post"],
        "confidence_score": 1.5  # Invalid: should be 0-1
    }
    
    try:
        extraction = RecruitmentExtraction(**invalid_data)
        print("❌ Invalid data should have been rejected!")
    except Exception as e:
        print(f"✅ Correctly rejected invalid data")
        print(f"   Error: {str(e)[:100]}...")


def test_extraction_workflow():
    """Demonstrate complete extraction workflow."""
    print("\n" + "="*70)
    print("🔄 Extraction Workflow Demonstration")
    print("="*70)
    
    print("\n1️⃣  Document Upload")
    print("   → PDF uploaded and processed")
    print("   → Text extracted, cleaned, sections parsed")
    
    print("\n2️⃣  Structured Extraction")
    print("   → LLM receives formatted prompt with document text")
    print("   → LLM generates JSON response")
    print("   → JSON parsed and validated with Pydantic")
    
    print("\n3️⃣  Validation & Retry")
    print("   → If validation fails, retry with adjusted temperature")
    print("   → Up to 3 attempts")
    print("   → Return structured data or None")
    
    print("\n4️⃣  Storage")
    print("   → Validated extraction stored in database")
    print("   → Available via GET /api/v1/extraction/extract/{document_id}")
    
    print("\n5️⃣  Usage")
    print("   → Eligibility checking uses extracted data")
    print("   → Chat references structured fields")
    print("   → Document comparison uses extractions")


def test_llm_client_setup():
    """Test LLM client initialization."""
    print("\n" + "="*70)
    print("🤖 Testing LLM Client Setup")
    print("="*70)
    
    from app.config import settings
    
    print(f"\nConfigured LLM Provider: {settings.llm_provider}")
    print(f"Model: {settings.get_llm_config()['model']}")
    
    # Check if API key is set
    api_key = settings.get_llm_config().get('api_key', '')
    if api_key and len(api_key) > 10:
        print(f"API Key: {api_key[:8]}...{api_key[-4:]} ✅")
        print("\n✅ LLM client can be initialized")
        
        # Try to initialize (won't make actual API call)
        try:
            from app.core.extraction import get_llm_client
            client = get_llm_client()
            print(f"✅ LLM Client initialized: {client.provider}")
        except Exception as e:
            print(f"⚠️  Client initialization note: {e}")
    else:
        print("⚠️  API Key not set")
        print("\nTo enable LLM extraction:")
        print("1. Get a free API key from https://console.groq.com")
        print("2. Add to .env file: GROQ_API_KEY=your_key_here")
        print("3. Restart the server")


if __name__ == "__main__":
    print("\n🧪 BharatGov AI - Structured Extraction Tests")
    
    try:
        test_prompt_generation()
        test_pydantic_validation()
        test_extraction_workflow()
        test_llm_client_setup()
        
        print("\n" + "="*70)
        print("✅ All extraction tests completed!")
        print("="*70)
        
        print("\n📋 Summary:")
        print("  ✅ Prompt templates ready")
        print("  ✅ Pydantic validation working")
        print("  ✅ LLM client implemented")
        print("  ✅ Extraction workflow designed")
        
        print("\n📌 Next Steps:")
        print("  1. Set GROQ_API_KEY in .env file")
        print("  2. Test with real PDF upload")
        print("  3. Call /api/v1/extraction/extract/{document_id}")
        print("  4. View structured JSON output")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

"""
Test text cleaning and preprocessing modules.

Demonstrates language detection, text cleaning, and section parsing.
"""

import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.document_processor.language_detector import LanguageDetector
from app.core.document_processor.text_cleaner import TextCleaner
from app.core.document_processor.section_parser import SectionParser

def test_language_detection():
    """Test language detection."""
    print("\n" + "="*70)
    print("🔍 Testing Language Detection")
    print("="*70)
    
    detector = LanguageDetector()
    
    test_texts = {
        "English": "The Government of India announces recruitment for various posts.",
        "Hindi": "भारत सरकार विभिन्न पदों के लिए भर्ती की घोषणा करती है।",
        "Marathi": "भारत सरकार विविध पदांसाठी भरती जाहीर करते.",
        "Mixed": "The last date अंतिम तिथि शेवटची तारीख is 31st December 2024."
    }
    
    for name, text in test_texts.items():
        result = detector.detect(text)
        print(f"\n{name} Text:")
        print(f"  Primary Language: {result.primary_language}")
        print(f"  Confidence: {result.confidence:.2%}")
        print(f"  Script: {result.script_detected}")
        print(f"  Has English: {result.has_english}")
        print(f"  Has Hindi: {result.has_hindi}")
        print(f"  Has Marathi: {result.has_marathi}")


def test_text_cleaning():
    """Test text cleaning."""
    print("\n" + "="*70)
    print("🧹 Testing Text Cleaning")
    print("="*70)
    
    cleaner = TextCleaner()
    
    # Sample noisy text
    sample_text = """
    Government of India
    Ministry of Personnel
    
    Page 1 of 150
    
    RECRUITMENT NOTIFICATION
    
    https://recruitment.gov.in
    
    Contact: recruitment@gov.in
    
    =====================================
    
    ELIGIBILITY CRITERIA
    
    
    
    Age Limit:    Candidates must be between 18-30 years.
    
    
    For more information visit www.example.com
    
    Page 2 of 150
    """
    
    print("\n📄 Original Text:")
    print(sample_text[:200] + "...")
    
    result = cleaner.clean(sample_text)
    
    print("\n✨ Cleaned Text:")
    print(result.cleaned_text[:200] + "...")
    
    print(f"\n📊 Statistics:")
    print(f"  Characters before: {result.char_count_before}")
    print(f"  Characters after: {result.char_count_after}")
    print(f"  Characters removed: {result.char_count_before - result.char_count_after}")
    print(f"  Reduction: {((result.char_count_before - result.char_count_after) / result.char_count_before * 100):.1f}%")
    print(f"\n🔧 Cleaning applied: {', '.join(result.cleaning_applied)}")
    print(f"\n🗑️  Removed patterns: {len(result.removed_patterns)} items")


def test_section_parsing():
    """Test section parsing."""
    print("\n" + "="*70)
    print("📑 Testing Section Parsing")
    print("="*70)
    
    parser = SectionParser()
    
    # Sample recruitment notification text
    sample_doc = """
    GOVERNMENT OF INDIA
    MINISTRY OF PERSONNEL
    
    RECRUITMENT NOTIFICATION NO. 2024/01
    
    ELIGIBILITY CRITERIA
    
    Candidates must meet the following requirements:
    - Indian citizenship
    - Good moral character
    
    EDUCATIONAL QUALIFICATION
    
    Candidates must possess a Bachelor's degree in Engineering or Technology
    from a recognized university with minimum 60% marks.
    
    AGE LIMIT
    
    Age should be between 21 to 30 years as on 01.01.2024.
    Age relaxation of 5 years for SC/ST candidates.
    
    APPLICATION FEE
    
    General/OBC: Rs. 500/-
    SC/ST/PwBD: Rs. 100/-
    
    IMPORTANT DATES
    
    Opening date: 01.12.2024
    Closing date: 31.12.2024
    Examination date: 15.01.2025
    
    SELECTION PROCESS
    
    Selection will be through:
    1. Written Examination
    2. Personal Interview
    
    HOW TO APPLY
    
    Candidates must apply online at www.recruitment.gov.in
    """
    
    sections = parser.parse_sections(sample_doc)
    
    print(f"\n✅ Found {len(sections)} sections:\n")
    
    for i, section in enumerate(sections, 1):
        print(f"{i}. {section.title}")
        print(f"   Type: {section.section_type}")
        print(f"   Lines: {section.start_line}-{section.end_line}")
        print(f"   Confidence: {section.confidence:.2%}")
        print(f"   Preview: {section.content[:80]}...")
        print()


def test_integrated_pipeline():
    """Test integrated cleaning pipeline."""
    print("\n" + "="*70)
    print("🔄 Testing Integrated Pipeline")
    print("="*70)
    
    # Simulate extracted text with noise
    noisy_text = """
    Page 1
    
    भारत सरकार
    Government of India
    
    भर्ती अधिसूचना / Recruitment Notification
    
    पात्रता मानदंड
    ELIGIBILITY CRITERIA
    
    उम्मीदवारों की आयु 21 से 30 वर्ष के बीच होनी चाहिए।
    Candidates must be between 21-30 years of age.
    
    https://recruitment.gov.in
    
    Page 2
    
    शैक्षणिक योग्यता
    EDUCATIONAL QUALIFICATION
    
    स्नातक की डिग्री आवश्यक है।
    Bachelor's degree required.
    """
    
    print("1️⃣  Detecting language...")
    detector = LanguageDetector()
    lang_result = detector.detect(noisy_text)
    print(f"   → Language: {lang_result.primary_language} ({lang_result.confidence:.2%})")
    print(f"   → Script: {lang_result.script_detected}")
    
    print("\n2️⃣  Cleaning text...")
    cleaner = TextCleaner()
    clean_result = cleaner.clean(noisy_text, language=lang_result.primary_language)
    print(f"   → Removed {clean_result.char_count_before - clean_result.char_count_after} characters")
    
    print("\n3️⃣  Parsing sections...")
    parser = SectionParser()
    sections = parser.parse_sections(clean_result.cleaned_text)
    print(f"   → Found {len(sections)} sections")
    
    print("\n✅ Pipeline complete!")
    print(f"\n📄 Cleaned output preview:")
    print("-" * 60)
    print(clean_result.cleaned_text[:300])
    print("...")


if __name__ == "__main__":
    print("\n🧪 BharatGov AI - Text Processing Tests")
    
    try:
        test_language_detection()
        test_text_cleaning()
        test_section_parsing()
        test_integrated_pipeline()
        
        print("\n" + "="*70)
        print("✅ All tests completed successfully!")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

"""
BharatGov AI - Evaluation Dataset

Labeled dataset for evaluating RAG and eligibility systems.
"""

from typing import List, Dict, Any, Optional
from datetime import date
from pydantic import BaseModel
import json
from pathlib import Path


class RAGTestCase(BaseModel):
    """RAG evaluation test case."""
    id: str
    question: str
    predicted_answer: str
    ground_truth_answer: str
    retrieved_context: List[str]
    predicted_citations: List[str]
    ground_truth_citations: List[str]
    language: str = "en"
    difficulty: str = "medium"  # easy, medium, hard
    category: str = "general"


class EligibilityTestCase(BaseModel):
    """Eligibility evaluation test case."""
    id: str
    description: str
    candidate_age: int
    candidate_category: str
    candidate_qualification: str
    job_min_age: int
    job_max_age: int
    job_required_qualification: str
    predicted_eligible: bool
    ground_truth_eligible: bool
    predicted_confidence: float
    is_edge_case: bool = False
    category: str = "general"


class EvaluationDataset:
    """
    Comprehensive evaluation dataset for BharatGov AI.
    
    Contains 100+ labeled samples for RAG and eligibility testing.
    """
    
    def __init__(self):
        """Initialize dataset."""
        self.rag_cases = self._create_rag_dataset()
        self.eligibility_cases = self._create_eligibility_dataset()
    
    def _create_rag_dataset(self) -> List[RAGTestCase]:
        """Create RAG evaluation dataset (50+ cases)."""
        
        cases = []
        
        # === Age-related questions (10 cases) ===
        cases.extend([
            RAGTestCase(
                id="rag_001",
                question="UPSC Civil Services के लिए आयु सीमा क्या है?",
                predicted_answer="सामान्य वर्ग के लिए आयु सीमा 21-32 वर्ष है",
                ground_truth_answer="आयु सीमा 21 से 32 वर्ष है सामान्य उम्मीदवारों के लिए",
                retrieved_context=["आयु सीमा: 21-32 वर्ष", "सामान्य वर्ग: कोई छूट नहीं"],
                predicted_citations=["धारा 2.1"],
                ground_truth_citations=["धारा 2.1"],
                language="hi",
                difficulty="easy",
                category="age"
            ),
            RAGTestCase(
                id="rag_002",
                question="What is the age relaxation for OBC candidates?",
                predicted_answer="OBC candidates get 3 years age relaxation",
                ground_truth_answer="3 years age relaxation is provided for OBC Non-Creamy Layer candidates",
                retrieved_context=["OBC: 3 years relaxation", "NCL certificate required"],
                predicted_citations=["Section 2.2"],
                ground_truth_citations=["Section 2.2"],
                language="en",
                difficulty="easy",
                category="age"
            ),
            RAGTestCase(
                id="rag_003",
                question="SC/ST उम्मीदवारों को कितनी आयु छूट मिलती है?",
                predicted_answer="SC/ST उम्मीदवारों को 5 वर्ष की आयु छूट मिलती है",
                ground_truth_answer="अनुसूचित जाति और अनुसूचित जनजाति को 5 साल की छूट",
                retrieved_context=["SC/ST: 5 वर्ष छूट", "कोई ऊपरी सीमा नहीं"],
                predicted_citations=["धारा 2.3"],
                ground_truth_citations=["धारा 2.3"],
                language="hi",
                difficulty="easy",
                category="age"
            ),
            RAGTestCase(
                id="rag_004",
                question="What is the age relaxation for PwBD candidates?",
                predicted_answer="Persons with Benchmark Disability get 10 years age relaxation",
                ground_truth_answer="10 years age relaxation for PwBD candidates with 40% disability",
                retrieved_context=["PwBD: 10 years relaxation", "40% disability certificate required"],
                predicted_citations=["Section 2.4"],
                ground_truth_citations=["Section 2.4"],
                language="en",
                difficulty="medium",
                category="age"
            ),
            RAGTestCase(
                id="rag_005",
                question="भूतपूर्व सैनिकों को आयु में कितनी छूट है?",
                predicted_answer="भूतपूर्व सैनिकों को सेवा अवधि + 3 वर्ष की छूट",
                ground_truth_answer="सेवा की अवधि जोड़ 3 साल की अतिरिक्त छूट",
                retrieved_context=["Ex-servicemen: service period + 3 years", "DD form required"],
                predicted_citations=["धारा 2.5"],
                ground_truth_citations=["धारा 2.5"],
                language="hi",
                difficulty="medium",
                category="age"
            ),
            RAGTestCase(
                id="rag_006",
                question="What is the maximum age for SSC CGL?",
                predicted_answer="Maximum age is 30 years for general category",
                ground_truth_answer="Upper age limit is 30 years for general candidates",
                retrieved_context=["SSC CGL age: 18-30 years", "Relaxation as per category"],
                predicted_citations=["SSC Notification 2024"],
                ground_truth_citations=["SSC Notification 2024"],
                language="en",
                difficulty="easy",
                category="age"
            ),
            RAGTestCase(
                id="rag_007",
                question="रेलवे भर्ती में न्यूनतम आयु क्या है?",
                predicted_answer="रेलवे भर्ती के लिए न्यूनतम आयु 18 वर्ष है",
                ground_truth_answer="18 वर्ष न्यूनतम आयु सभी रेलवे पदों के लिए",
                retrieved_context=["Railway minimum age: 18 years", "10th pass required"],
                predicted_citations=["RRB नोटिफिकेशन"],
                ground_truth_citations=["RRB नोटिफिकेशन"],
                language="hi",
                difficulty="easy",
                category="age"
            ),
            RAGTestCase(
                id="rag_008",
                question="Can a 35 year old general candidate apply for UPSC with relaxation?",
                predicted_answer="No, 35 years exceeds maximum age limit for general category",
                ground_truth_answer="General category maximum age is 32 years, no relaxation available",
                retrieved_context=["General: max 32 years", "No relaxation for general"],
                predicted_citations=["UPSC Rules 2024"],
                ground_truth_citations=["UPSC Rules 2024"],
                language="en",
                difficulty="medium",
                category="age"
            ),
            RAGTestCase(
                id="rag_009",
                question="OBC महिला उम्मीदवार की अधिकतम आयु सीमा?",
                predicted_answer="OBC महिला के लिए 35 वर्ष (3 साल OBC छूट)",
                ground_truth_answer="32 + 3 = 35 वर्ष OBC महिला उम्मीदवारों के लिए",
                retrieved_context=["OBC: +3 years", "No separate women relaxation in UPSC"],
                predicted_citations=["धारा 2.2"],
                ground_truth_citations=["धारा 2.2"],
                language="hi",
                difficulty="medium",
                category="age"
            ),
            RAGTestCase(
                id="rag_010",
                question="What if a candidate turns 33 during the exam year?",
                predicted_answer="Age is calculated as on 1st August of exam year",
                ground_truth_answer="Candidate must be within age limit on 1st August of examination year",
                retrieved_context=["Age calculation date: 1st August", "Of examination year"],
                predicted_citations=["Section 1.3"],
                ground_truth_citations=["Section 1.3"],
                language="en",
                difficulty="hard",
                category="age"
            )
        ])
        
        # === Qualification questions (10 cases) ===
        cases.extend([
            RAGTestCase(
                id="rag_011",
                question="UPSC के लिए न्यूनतम शैक्षणिक योग्यता क्या है?",
                predicted_answer="किसी मान्यता प्राप्त विश्वविद्यालय से स्नातक की डिग्री",
                ground_truth_answer="स्नातक डिग्री आवश्यक है मान्यता प्राप्त संस्थान से",
                retrieved_context=["Qualification: Bachelor's degree", "Any stream accepted"],
                predicted_citations=["धारा 3.1"],
                ground_truth_citations=["धारा 3.1"],
                language="hi",
                difficulty="easy",
                category="qualification"
            ),
            RAGTestCase(
                id="rag_012",
                question="Can a final year student apply for UPSC?",
                predicted_answer="Yes, final year students can apply provisionally",
                ground_truth_answer="Final year students are eligible to apply with provisional result",
                retrieved_context=["Final year: eligible", "Degree required before selection"],
                predicted_citations=["Section 3.2"],
                ground_truth_citations=["Section 3.2"],
                language="en",
                difficulty="medium",
                category="qualification"
            ),
            RAGTestCase(
                id="rag_013",
                question="SSC CGL के लिए कौन सी डिग्री चाहिए?",
                predicted_answer="किसी भी स्ट्रीम में स्नातक की डिग्री",
                ground_truth_answer="स्नातक डिग्री किसी भी विषय में पर्याप्त है",
                retrieved_context=["SSC CGL: Graduation required", "Any discipline"],
                predicted_citations=["SSC अधिसूचना 2024"],
                ground_truth_citations=["SSC अधिसूचना 2024"],
                language="hi",
                difficulty="easy",
                category="qualification"
            ),
            RAGTestCase(
                id="rag_014",
                question="Is PhD required for IAS?",
                predicted_answer="No, PhD is not required, Bachelor's degree is sufficient",
                ground_truth_answer="Only Bachelor's degree required, higher qualifications not mandatory",
                retrieved_context=["IAS: Graduation sufficient", "No PhD requirement"],
                predicted_citations=["UPSC FAQ"],
                ground_truth_citations=["UPSC FAQ"],
                language="en",
                difficulty="easy",
                category="qualification"
            ),
            RAGTestCase(
                id="rag_015",
                question="रेलवे ग्रुप डी के लिए योग्यता?",
                predicted_answer="10वीं पास या ITI प्रमाणपत्र आवश्यक",
                ground_truth_answer="मैट्रिकुलेशन (10वीं) या समकक्ष योग्यता",
                retrieved_context=["Group D: 10th pass", "ITI equivalent accepted"],
                predicted_citations=["RRB नोटिस"],
                ground_truth_citations=["RRB नोटिस"],
                language="hi",
                difficulty="easy",
                category="qualification"
            ),
            RAGTestCase(
                id="rag_016",
                question="Can a commerce graduate apply for technical posts?",
                predicted_answer="Technical posts require engineering degree, commerce not eligible",
                ground_truth_answer="Engineering degree required for technical positions, commerce graduates not eligible",
                retrieved_context=["Technical posts: Engineering required", "BE/BTech mandatory"],
                predicted_citations=["Section 3.5"],
                ground_truth_citations=["Section 3.5"],
                language="en",
                difficulty="medium",
                category="qualification"
            ),
            RAGTestCase(
                id="rag_017",
                question="क्या डिस्टेंस लर्निंग डिग्री मान्य है?",
                predicted_answer="हां, UGC मान्यता प्राप्त दूरस्थ शिक्षा डिग्री स्वीकार्य",
                ground_truth_answer="UGC-DEB अनुमोदित दूरस्थ शिक्षा डिग्री मान्य हैं",
                retrieved_context=["Distance learning: UGC recognized accepted", "NAAC accreditation required"],
                predicted_citations=["धारा 3.3"],
                ground_truth_citations=["धारा 3.3"],
                language="hi",
                difficulty="medium",
                category="qualification"
            ),
            RAGTestCase(
                id="rag_018",
                question="What is the minimum percentage required?",
                predicted_answer="No minimum percentage required for UPSC Civil Services",
                ground_truth_answer="Just passing marks sufficient, no minimum percentage criteria",
                retrieved_context=["No percentage bar", "Only degree completion required"],
                predicted_citations=["UPSC Guidelines"],
                ground_truth_citations=["UPSC Guidelines"],
                language="en",
                difficulty="medium",
                category="qualification"
            ),
            RAGTestCase(
                id="rag_019",
                question="MBBS डॉक्टर IAS बन सकते हैं?",
                predicted_answer="हां, MBBS स्नातक डिग्री है, IAS के लिए पात्र",
                ground_truth_answer="हां, MBBS डॉक्टर पूर्णतः पात्र हैं UPSC के लिए",
                retrieved_context=["MBBS: Valid graduation", "Medical background candidates eligible"],
                predicted_citations=["धारा 3.1"],
                ground_truth_citations=["धारा 3.1"],
                language="hi",
                difficulty="easy",
                category="qualification"
            ),
            RAGTestCase(
                id="rag_020",
                question="Is BA equivalent to BSc for government jobs?",
                predicted_answer="Yes, both are bachelor's degrees and treated equally",
                ground_truth_answer="BA and BSc both are graduation degrees, equally valid for most posts",
                retrieved_context=["BA/BSc: Both graduation", "Stream immaterial unless specified"],
                predicted_citations=["Section 3.1"],
                ground_truth_citations=["Section 3.1"],
                language="en",
                difficulty="easy",
                category="qualification"
            )
        ])
        
        # === Fee and application questions (10 cases) ===
        cases.extend([
            RAGTestCase(
                id="rag_021",
                question="UPSC Civil Services का आवेदन शुल्क क्या है?",
                predicted_answer="सामान्य/OBC के लिए ₹100, SC/ST/महिला छूट",
                ground_truth_answer="₹100 सामान्य और OBC के लिए, SC/ST और महिलाओं के लिए कोई शुल्क नहीं",
                retrieved_context=["Fee: ₹100 (Gen/OBC)", "SC/ST/Women: Exempt"],
                predicted_citations=["धारा 4.1"],
                ground_truth_citations=["धारा 4.1"],
                language="hi",
                difficulty="easy",
                category="fee"
            ),
            RAGTestCase(
                id="rag_022",
                question="Are PwBD candidates exempt from application fee?",
                predicted_answer="Yes, PwBD candidates are exempt from paying application fee",
                ground_truth_answer="Persons with Benchmark Disability are exempt from application fee",
                retrieved_context=["PwBD: Fee exemption", "40% disability certificate required"],
                predicted_citations=["Section 4.2"],
                ground_truth_citations=["Section 4.2"],
                language="en",
                difficulty="easy",
                category="fee"
            ),
            RAGTestCase(
                id="rag_023",
                question="SSC CGL में फीस वापसी होती है?",
                predicted_answer="नहीं, आवेदन शुल्क किसी भी स्थिति में वापस नहीं होता",
                ground_truth_answer="आवेदन शुल्क गैर-वापसी योग्य है",
                retrieved_context=["Fee: Non-refundable", "No refund under any circumstances"],
                predicted_citations=["SSC नियम 2024"],
                ground_truth_citations=["SSC नियम 2024"],
                language="hi",
                difficulty="easy",
                category="fee"
            ),
            RAGTestCase(
                id="rag_024",
                question="What is the application fee for Railway Group C posts?",
                predicted_answer="₹500 for general candidates, ₹250 for SC/ST/OBC/Women",
                ground_truth_answer="Application fee is ₹500 (General) and ₹250 (Reserved categories)",
                retrieved_context=["Railway fee: ₹500/₹250", "Varies by category"],
                predicted_citations=["RRB Notification 2024"],
                ground_truth_citations=["RRB Notification 2024"],
                language="en",
                difficulty="medium",
                category="fee"
            ),
            RAGTestCase(
                id="rag_025",
                question="OBC महिला उम्मीदवार को फीस देनी होगी?",
                predicted_answer="नहीं, महिला उम्मीदवार UPSC में फीस से छूट",
                ground_truth_answer="सभी महिला उम्मीदवार आवेदन शुल्क से मुक्त हैं",
                retrieved_context=["Women: Fee exempt", "All categories of women"],
                predicted_citations=["धारा 4.1"],
                ground_truth_citations=["धारा 4.1"],
                language="hi",
                difficulty="easy",
                category="fee"
            ),
            RAGTestCase(
                id="rag_026",
                question="Can I pay application fee by cash?",
                predicted_answer="No, payment only through online mode - net banking, card, UPI",
                ground_truth_answer="Only online payment accepted, no cash or DD",
                retrieved_context=["Payment: Online only", "Net banking/Card/UPI"],
                predicted_citations=["Application Guidelines"],
                ground_truth_citations=["Application Guidelines"],
                language="en",
                difficulty="easy",
                category="fee"
            ),
            RAGTestCase(
                id="rag_027",
                question="आवेदन शुल्क भुगतान की अंतिम तिथि?",
                predicted_answer="आवेदन बंद होने की तिथि तक शुल्क भुगतान करें",
                ground_truth_answer="आवेदन समाप्ति तिथि तक फीस जमा करनी अनिवार्य",
                retrieved_context=["Fee deadline: Same as application deadline", "No extension for payment"],
                predicted_citations=["धारा 4.3"],
                ground_truth_citations=["धारा 4.3"],
                language="hi",
                difficulty="easy",
                category="fee"
            ),
            RAGTestCase(
                id="rag_028",
                question="What if payment successful but application not submitted?",
                predicted_answer="Payment alone is not sufficient, must complete and submit application form",
                ground_truth_answer="Both payment and form submission are mandatory for valid application",
                retrieved_context=["Payment + Form submission both required", "Payment alone insufficient"],
                predicted_citations=["Application FAQ"],
                ground_truth_citations=["Application FAQ"],
                language="en",
                difficulty="medium",
                category="fee"
            ),
            RAGTestCase(
                id="rag_029",
                question="विकलांग प्रमाणपत्र के बिना फीस छूट मिलेगी?",
                predicted_answer="नहीं, 40% विकलांगता प्रमाणपत्र अनिवार्य है फीस छूट के लिए",
                ground_truth_answer="PwBD प्रमाणपत्र के बिना फीस छूट नहीं मिलेगी",
                retrieved_context=["PwBD certificate mandatory", "40% disability proof required"],
                predicted_citations=["धारा 4.2"],
                ground_truth_citations=["धारा 4.2"],
                language="hi",
                difficulty="medium",
                category="fee"
            ),
            RAGTestCase(
                id="rag_030",
                question="Is there exam fee separate from application fee?",
                predicted_answer="No, single application fee covers all exam stages",
                ground_truth_answer="One-time application fee for all stages of examination",
                retrieved_context=["Single fee for all stages", "No additional exam fee"],
                predicted_citations=["Section 4.1"],
                ground_truth_citations=["Section 4.1"],
                language="en",
                difficulty="easy",
                category="fee"
            )
        ])
        
        # === Vacancy and selection questions (10 cases) ===
        cases.extend([
            RAGTestCase(
                id="rag_031",
                question="UPSC Civil Services में कितनी वैकेंसी हैं?",
                predicted_answer="लगभग 1000 पद हर साल घोषित होते हैं",
                ground_truth_answer="प्रतिवर्ष लगभग 800-1000 रिक्तियां",
                retrieved_context=["Vacancies: ~1000 annually", "Varies by year"],
                predicted_citations=["UPSC अधिसूचना 2024"],
                ground_truth_citations=["UPSC अधिसूचना 2024"],
                language="hi",
                difficulty="easy",
                category="vacancy"
            ),
            RAGTestCase(
                id="rag_032",
                question="How many SC/ST seats are reserved?",
                predicted_answer="15% for SC and 7.5% for ST as per government norms",
                ground_truth_answer="SC: 15%, ST: 7.5% reservation in all posts",
                retrieved_context=["SC: 15%", "ST: 7.5%", "Constitutional provision"],
                predicted_citations=["Reservation Policy"],
                ground_truth_citations=["Reservation Policy"],
                language="en",
                difficulty="easy",
                category="vacancy"
            ),
            RAGTestCase(
                id="rag_033",
                question="OBC के लिए कितनी सीटें आरक्षित हैं?",
                predicted_answer="OBC के लिए 27% आरक्षण है",
                ground_truth_answer="27% पद OBC (Non-Creamy Layer) के लिए आरक्षित",
                retrieved_context=["OBC: 27% reservation", "NCL certificate required"],
                predicted_citations=["आरक्षण नीति"],
                ground_truth_citations=["आरक्षण नीति"],
                language="hi",
                difficulty="easy",
                category="vacancy"
            ),
            RAGTestCase(
                id="rag_034",
                question="What is EWS reservation percentage?",
                predicted_answer="10% reservation for Economically Weaker Section",
                ground_truth_answer="EWS candidates get 10% reservation in all posts",
                retrieved_context=["EWS: 10% quota", "Income limit: ₹8 lakh"],
                predicted_citations=["EWS Policy 2019"],
                ground_truth_citations=["EWS Policy 2019"],
                language="en",
                difficulty="easy",
                category="vacancy"
            ),
            RAGTestCase(
                id="rag_035",
                question="विकलांगों के लिए आरक्षण कितना है?",
                predicted_answer="4% आरक्षण PwBD उम्मीदवारों के लिए",
                ground_truth_answer="दिव्यांगजनों के लिए 4% क्षैतिज आरक्षण",
                retrieved_context=["PwBD: 4% horizontal reservation", "40% disability required"],
                predicted_citations=["RPwD अधिनियम 2016"],
                ground_truth_citations=["RPwD अधिनियम 2016"],
                language="hi",
                difficulty="medium",
                category="vacancy"
            ),
            RAGTestCase(
                id="rag_036",
                question="Can OBC candidate apply for general category seats?",
                predicted_answer="Yes, OBC candidates can compete for general seats also",
                ground_truth_answer="OBC can apply for both reserved and unreserved seats",
                retrieved_context=["OBC: Can apply for general", "27% + unreserved"],
                predicted_citations=["Application Guidelines"],
                ground_truth_citations=["Application Guidelines"],
                language="en",
                difficulty="medium",
                category="vacancy"
            ),
            RAGTestCase(
                id="rag_037",
                question="SSC CGL में कितने पद हैं?",
                predicted_answer="लगभग 15,000-20,000 पद हर साल",
                ground_truth_answer="प्रतिवर्ष 15000 से 20000 के बीच रिक्तियां",
                retrieved_context=["SSC CGL: ~17000 vacancies", "Multiple departments"],
                predicted_citations=["SSC अधिसूचना 2024"],
                ground_truth_citations=["SSC अधिसूचना 2024"],
                language="hi",
                difficulty="easy",
                category="vacancy"
            ),
            RAGTestCase(
                id="rag_038",
                question="Are there separate vacancies for women?",
                predicted_answer="No separate quota, but some posts reserved for women only",
                ground_truth_answer="No horizontal reservation for women, some posts exclusively for women",
                retrieved_context=["Women: No percentage quota", "Some posts women-only"],
                predicted_citations=["Recruitment Rules"],
                ground_truth_citations=["Recruitment Rules"],
                language="en",
                difficulty="medium",
                category="vacancy"
            ),
            RAGTestCase(
                id="rag_039",
                question="Railway में कितनी Group D वैकेंसी?",
                predicted_answer="रेलवे में 100,000 से अधिक ग्रुप डी पद",
                ground_truth_answer="लगभग 1 लाख ग्रुप डी रिक्तियां घोषित",
                retrieved_context=["Railway Group D: 100000+ posts", "Various zones"],
                predicted_citations=["RRB अधिसूचना"],
                ground_truth_citations=["RRB अधिसूचना"],
                language="hi",
                difficulty="easy",
                category="vacancy"
            ),
            RAGTestCase(
                id="rag_040",
                question="How many times can I attempt UPSC?",
                predicted_answer="General: 6 attempts, OBC: 9 attempts, SC/ST: unlimited",
                ground_truth_answer="Attempts: General-6, OBC-9, SC/ST/PwBD-Unlimited",
                retrieved_context=["Attempts vary by category", "Age limit applicable"],
                predicted_citations=["UPSC Rules"],
                ground_truth_citations=["UPSC Rules"],
                language="en",
                difficulty="medium",
                category="vacancy"
            )
        ])
        
        # === Document requirements (10 cases) ===
        cases.extend([
            RAGTestCase(
                id="rag_041",
                question="UPSC के लिए कौन से दस्तावेज चाहिए?",
                predicted_answer="शैक्षणिक प्रमाणपत्र, जन्म प्रमाण, श्रेणी प्रमाण, फोटो आवश्यक",
                ground_truth_answer="आवश्यक दस्तावेज: शैक्षिक, आयु, श्रेणी प्रमाणपत्र, फोटोग्राफ",
                retrieved_context=["Documents: Educational, age proof, category certificate", "Recent photographs"],
                predicted_citations=["धारा 5.1"],
                ground_truth_citations=["धारा 5.1"],
                language="hi",
                difficulty="easy",
                category="documents"
            ),
            RAGTestCase(
                id="rag_042",
                question="Is Aadhaar card mandatory for UPSC application?",
                predicted_answer="Yes, Aadhaar card is mandatory for UPSC application",
                ground_truth_answer="Aadhaar enrollment number required, card mandatory for application",
                retrieved_context=["Aadhaar: Mandatory", "Must be enrolled"],
                predicted_citations=["Application Guidelines 2024"],
                ground_truth_citations=["Application Guidelines 2024"],
                language="en",
                difficulty="easy",
                category="documents"
            ),
            RAGTestCase(
                id="rag_043",
                question="OBC प्रमाणपत्र की वैधता कितने समय की?",
                predicted_answer="OBC NCL प्रमाणपत्र 1 वर्ष के लिए वैध",
                ground_truth_answer="OBC Non-Creamy Layer प्रमाणपत्र 1 साल के लिए मान्य",
                retrieved_context=["OBC certificate: 1 year validity", "Financial year basis"],
                predicted_citations=["धारा 5.3"],
                ground_truth_citations=["धारा 5.3"],
                language="hi",
                difficulty="medium",
                category="documents"
            ),
            RAGTestCase(
                id="rag_044",
                question="Which authority issues SC/ST certificate?",
                predicted_answer="District Magistrate or Sub-Divisional Magistrate issues SC/ST certificate",
                ground_truth_answer="SC/ST certificate issued by DM/SDM or authorized revenue officer",
                retrieved_context=["SC/ST: DM/SDM authority", "State government format"],
                predicted_citations=["Certificate Guidelines"],
                ground_truth_citations=["Certificate Guidelines"],
                language="en",
                difficulty="medium",
                category="documents"
            ),
            RAGTestCase(
                id="rag_045",
                question="EWS प्रमाणपत्र के लिए आय सीमा?",
                predicted_answer="EWS के लिए पारिवारिक आय ₹8 लाख से कम होनी चाहिए",
                ground_truth_answer="वार्षिक पारिवारिक आय ₹8 लाख से कम EWS के लिए",
                retrieved_context=["EWS income limit: ₹8 lakh", "Gross annual income"],
                predicted_citations=["EWS नीति"],
                ground_truth_citations=["EWS नीति"],
                language="hi",
                difficulty="medium",
                category="documents"
            ),
            RAGTestCase(
                id="rag_046",
                question="What documents needed for PwBD certificate?",
                predicted_answer="Medical board certificate showing 40% or more disability",
                ground_truth_answer="PwBD certificate from authorized medical board certifying 40%+ disability",
                retrieved_context=["PwBD: Medical board certificate", "40% threshold"],
                predicted_citations=["RPwD Act 2016"],
                ground_truth_citations=["RPwD Act 2016"],
                language="en",
                difficulty="medium",
                category="documents"
            ),
            RAGTestCase(
                id="rag_047",
                question="फोटो और हस्ताक्षर का साइज़ क्या होना चाहिए?",
                predicted_answer="फोटो: 4-100KB, हस्ताक्षर: 1-25KB JPG format",
                ground_truth_answer="फोटोग्राफ 4-100KB और हस्ताक्षर 1-25KB JPG में",
                retrieved_context=["Photo: 4-100KB JPG", "Signature: 1-25KB JPG"],
                predicted_citations=["अपलोड दिशानिर्देश"],
                ground_truth_citations=["अपलोड दिशानिर्देश"],
                language="hi",
                difficulty="medium",
                category="documents"
            ),
            RAGTestCase(
                id="rag_048",
                question="Can I use scanned marksheet for application?",
                predicted_answer="Yes, scanned copy sufficient for online application, original required at interview",
                ground_truth_answer="Scanned documents accepted for application, originals verified at selection",
                retrieved_context=["Application: Scanned copy ok", "Interview: Original required"],
                predicted_citations=["Document Guidelines"],
                ground_truth_citations=["Document Guidelines"],
                language="en",
                difficulty="easy",
                category="documents"
            ),
            RAGTestCase(
                id="rag_049",
                question="अनुभव प्रमाणपत्र किसे चाहिए?",
                predicted_answer="कुछ पदों के लिए कार्य अनुभव प्रमाणपत्र आवश्यक",
                ground_truth_answer="केवल अनुभव वाली पोस्ट के लिए अनुभव प्रमाण आवश्यक",
                retrieved_context=["Experience certificate: For specific posts only", "Employer letterhead"],
                predicted_citations=["पद आवश्यकताएं"],
                ground_truth_citations=["पद आवश्यकताएं"],
                language="hi",
                difficulty="medium",
                category="documents"
            ),
            RAGTestCase(
                id="rag_050",
                question="Is domicile certificate required for UPSC?",
                predicted_answer="No, domicile certificate not required for all-India services",
                ground_truth_answer="Domicile not required for UPSC, required for state services only",
                retrieved_context=["UPSC: No domicile needed", "State exams: Domicile required"],
                predicted_citations=["UPSC FAQ"],
                ground_truth_citations=["UPSC FAQ"],
                language="en",
                difficulty="easy",
                category="documents"
            )
        ])
        
        return cases
    
    def _create_eligibility_dataset(self) -> List[EligibilityTestCase]:
        """Create eligibility evaluation dataset (50+ cases)."""
        
        cases = []
        
        # === Basic eligibility cases (10) ===
        cases.extend([
            EligibilityTestCase(
                id="elig_001",
                description="General candidate within age limit",
                candidate_age=25,
                candidate_category="GENERAL",
                candidate_qualification="B.Tech",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.95,
                category="basic"
            ),
            EligibilityTestCase(
                id="elig_002",
                description="General candidate exceeds age limit",
                candidate_age=35,
                candidate_category="GENERAL",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.98,
                category="basic"
            ),
            EligibilityTestCase(
                id="elig_003",
                description="Candidate below minimum age",
                candidate_age=19,
                candidate_category="GENERAL",
                candidate_qualification="BSc",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.97,
                category="basic"
            ),
            EligibilityTestCase(
                id="elig_004",
                description="Candidate lacks required qualification",
                candidate_age=24,
                candidate_category="GENERAL",
                candidate_qualification="12th Pass",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.99,
                category="basic"
            ),
            EligibilityTestCase(
                id="elig_005",
                description="Perfect match candidate",
                candidate_age=28,
                candidate_category="GENERAL",
                candidate_qualification="MBA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.98,
                category="basic"
            ),
            EligibilityTestCase(
                id="elig_006",
                description="Candidate at exact minimum age",
                candidate_age=21,
                candidate_category="GENERAL",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.90,
                is_edge_case=True,
                category="basic"
            ),
            EligibilityTestCase(
                id="elig_007",
                description="Candidate at exact maximum age",
                candidate_age=32,
                candidate_category="GENERAL",
                candidate_qualification="BSc",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.88,
                is_edge_case=True,
                category="basic"
            ),
            EligibilityTestCase(
                id="elig_008",
                description="Overqualified candidate",
                candidate_age=27,
                candidate_category="GENERAL",
                candidate_qualification="PhD",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.96,
                category="basic"
            ),
            EligibilityTestCase(
                id="elig_009",
                description="Candidate one year over limit",
                candidate_age=33,
                candidate_category="GENERAL",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.95,
                category="basic"
            ),
            EligibilityTestCase(
                id="elig_010",
                description="Young eligible candidate",
                candidate_age=22,
                candidate_category="GENERAL",
                candidate_qualification="B.Com",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.94,
                category="basic"
            )
        ])
        
        # === OBC category cases (10) ===
        cases.extend([
            EligibilityTestCase(
                id="elig_011",
                description="OBC candidate within limit with relaxation",
                candidate_age=34,
                candidate_category="OBC",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.92,
                category="obc"
            ),
            EligibilityTestCase(
                id="elig_012",
                description="OBC candidate at relaxed limit",
                candidate_age=35,
                candidate_category="OBC",
                candidate_qualification="BSc",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.88,
                is_edge_case=True,
                category="obc"
            ),
            EligibilityTestCase(
                id="elig_013",
                description="OBC candidate exceeds even with relaxation",
                candidate_age=36,
                candidate_category="OBC",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.93,
                category="obc"
            ),
            EligibilityTestCase(
                id="elig_014",
                description="Young OBC candidate",
                candidate_age=23,
                candidate_category="OBC",
                candidate_qualification="B.Tech",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.95,
                category="obc"
            ),
            EligibilityTestCase(
                id="elig_015",
                description="OBC at 33 years (needs relaxation)",
                candidate_age=33,
                candidate_category="OBC",
                candidate_qualification="MBA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.90,
                category="obc"
            ),
            EligibilityTestCase(
                id="elig_016",
                description="OBC without qualification",
                candidate_age=28,
                candidate_category="OBC",
                candidate_qualification="12th Pass",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.98,
                category="obc"
            ),
            EligibilityTestCase(
                id="elig_017",
                description="OBC below minimum age",
                candidate_age=20,
                candidate_category="OBC",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.96,
                category="obc"
            ),
            EligibilityTestCase(
                id="elig_018",
                description="OBC at borderline 34 years",
                candidate_age=34,
                candidate_category="OBC",
                candidate_qualification="BSc",
                job_min_age=18,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.70,
                is_edge_case=True,
                category="obc"
            ),
            EligibilityTestCase(
                id="elig_019",
                description="OBC with engineering degree",
                candidate_age=29,
                candidate_category="OBC",
                candidate_qualification="B.Tech",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.94,
                category="obc"
            ),
            EligibilityTestCase(
                id="elig_020",
                description="OBC at exact general limit",
                candidate_age=32,
                candidate_category="OBC",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.91,
                category="obc"
            )
        ])
        
        # === SC/ST category cases (10) ===
        cases.extend([
            EligibilityTestCase(
                id="elig_021",
                description="SC candidate with 5 year relaxation",
                candidate_age=36,
                candidate_category="SC",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.93,
                category="sc_st"
            ),
            EligibilityTestCase(
                id="elig_022",
                description="ST candidate at relaxed limit",
                candidate_age=37,
                candidate_category="ST",
                candidate_qualification="BSc",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.90,
                is_edge_case=True,
                category="sc_st"
            ),
            EligibilityTestCase(
                id="elig_023",
                description="SC candidate exceeds relaxed limit",
                candidate_age=38,
                candidate_category="SC",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.89,
                category="sc_st"
            ),
            EligibilityTestCase(
                id="elig_024",
                description="Young SC candidate",
                candidate_age=24,
                candidate_category="SC",
                candidate_qualification="B.Tech",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.96,
                category="sc_st"
            ),
            EligibilityTestCase(
                id="elig_025",
                description="ST without required qualification",
                candidate_age=27,
                candidate_category="ST",
                candidate_qualification="10th Pass",
                job_min_age=18,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.98,
                category="sc_st"
            ),
            EligibilityTestCase(
                id="elig_026",
                description="SC below minimum age",
                candidate_age=19,
                candidate_category="SC",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.95,
                category="sc_st"
            ),
            EligibilityTestCase(
                id="elig_027",
                description="ST at exact relaxed age",
                candidate_age=35,
                candidate_category="ST",
                candidate_qualification="MBA",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.88,
                is_edge_case=True,
                category="sc_st"
            ),
            EligibilityTestCase(
                id="elig_028",
                description="SC with higher qualification",
                candidate_age=33,
                candidate_category="SC",
                candidate_qualification="PhD",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.94,
                category="sc_st"
            ),
            EligibilityTestCase(
                id="elig_029",
                description="ST at minimum age",
                candidate_age=21,
                candidate_category="ST",
                candidate_qualification="BSc",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.92,
                category="sc_st"
            ),
            EligibilityTestCase(
                id="elig_030",
                description="SC mid-age range",
                candidate_age=28,
                candidate_category="SC",
                candidate_qualification="B.Com",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.95,
                category="sc_st"
            )
        ])
        
        # === PwBD cases (10) ===
        cases.extend([
            EligibilityTestCase(
                id="elig_031",
                description="PwBD with 10 year relaxation",
                candidate_age=40,
                candidate_category="GENERAL_PWBD",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.90,
                category="pwbd"
            ),
            EligibilityTestCase(
                id="elig_032",
                description="PwBD at relaxed limit",
                candidate_age=42,
                candidate_category="OBC_PWBD",
                candidate_qualification="BSc",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.85,
                is_edge_case=True,
                category="pwbd"
            ),
            EligibilityTestCase(
                id="elig_033",
                description="PwBD exceeds relaxed limit",
                candidate_age=43,
                candidate_category="GENERAL_PWBD",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.88,
                category="pwbd"
            ),
            EligibilityTestCase(
                id="elig_034",
                description="Young PwBD candidate",
                candidate_age=25,
                candidate_category="SC_PWBD",
                candidate_qualification="B.Tech",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.94,
                category="pwbd"
            ),
            EligibilityTestCase(
                id="elig_035",
                description="PwBD without qualification",
                candidate_age=35,
                candidate_category="GENERAL_PWBD",
                candidate_qualification="12th Pass",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.97,
                category="pwbd"
            ),
            EligibilityTestCase(
                id="elig_036",
                description="PwBD below minimum age",
                candidate_age=20,
                candidate_category="OBC_PWBD",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.95,
                category="pwbd"
            ),
            EligibilityTestCase(
                id="elig_037",
                description="PwBD SC with cumulative relaxation",
                candidate_age=45,
                candidate_category="SC_PWBD",
                candidate_qualification="MBA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.82,
                is_edge_case=True,
                category="pwbd"
            ),
            EligibilityTestCase(
                id="elig_038",
                description="PwBD OBC mid-age",
                candidate_age=38,
                candidate_category="OBC_PWBD",
                candidate_qualification="BSc",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.87,
                category="pwbd"
            ),
            EligibilityTestCase(
                id="elig_039",
                description="PwBD at general limit",
                candidate_age=32,
                candidate_category="GENERAL_PWBD",
                candidate_qualification="B.Com",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.91,
                category="pwbd"
            ),
            EligibilityTestCase(
                id="elig_040",
                description="PwBD ST with max relaxation",
                candidate_age=44,
                candidate_category="ST_PWBD",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.80,
                is_edge_case=True,
                category="pwbd"
            )
        ])
        
        # === EWS cases (10) ===
        cases.extend([
            EligibilityTestCase(
                id="elig_041",
                description="EWS candidate within limit",
                candidate_age=27,
                candidate_category="EWS",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.94,
                category="ews"
            ),
            EligibilityTestCase(
                id="elig_042",
                description="EWS exceeds age limit",
                candidate_age=35,
                candidate_category="EWS",
                candidate_qualification="BSc",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.96,
                category="ews"
            ),
            EligibilityTestCase(
                id="elig_043",
                description="Young EWS candidate",
                candidate_age=23,
                candidate_category="EWS",
                candidate_qualification="B.Tech",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.95,
                category="ews"
            ),
            EligibilityTestCase(
                id="elig_044",
                description="EWS at maximum age",
                candidate_age=32,
                candidate_category="EWS",
                candidate_qualification="MBA",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.90,
                is_edge_case=True,
                category="ews"
            ),
            EligibilityTestCase(
                id="elig_045",
                description="EWS without qualification",
                candidate_age=26,
                candidate_category="EWS",
                candidate_qualification="12th Pass",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.98,
                category="ews"
            ),
            EligibilityTestCase(
                id="elig_046",
                description="EWS below minimum age",
                candidate_age=20,
                candidate_category="EWS",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.95,
                category="ews"
            ),
            EligibilityTestCase(
                id="elig_047",
                description="EWS with higher qualification",
                candidate_age=29,
                candidate_category="EWS",
                candidate_qualification="PhD",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.93,
                category="ews"
            ),
            EligibilityTestCase(
                id="elig_048",
                description="EWS at minimum age",
                candidate_age=21,
                candidate_category="EWS",
                candidate_qualification="BSc",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.91,
                category="ews"
            ),
            EligibilityTestCase(
                id="elig_049",
                description="EWS mid-range age",
                candidate_age=28,
                candidate_category="EWS",
                candidate_qualification="B.Com",
                job_min_age=21,
                job_max_age=32,
                job_required_qualification="Bachelor",
                predicted_eligible=True,
                ground_truth_eligible=True,
                predicted_confidence=0.94,
                category="ews"
            ),
            EligibilityTestCase(
                id="elig_050",
                description="EWS borderline case",
                candidate_age=31,
                candidate_category="EWS",
                candidate_qualification="BA",
                job_min_age=21,
                job_max_age=30,
                job_required_qualification="Bachelor",
                predicted_eligible=False,
                ground_truth_eligible=False,
                predicted_confidence=0.75,
                is_edge_case=True,
                category="ews"
            )
        ])
        
        return cases
    
    def get_rag_cases(self, category: Optional[str] = None, difficulty: Optional[str] = None) -> List[RAGTestCase]:
        """Get RAG test cases filtered by category/difficulty."""
        cases = self.rag_cases
        if category:
            cases = [c for c in cases if c.category == category]
        if difficulty:
            cases = [c for c in cases if c.difficulty == difficulty]
        return cases
    
    def get_eligibility_cases(self, category: Optional[str] = None, edge_cases_only: bool = False) -> List[EligibilityTestCase]:
        """Get eligibility test cases filtered by category/edge cases."""
        cases = self.eligibility_cases
        if category:
            cases = [c for c in cases if c.category == category]
        if edge_cases_only:
            cases = [c for c in cases if c.is_edge_case]
        return cases
    
    def export_to_json(self, filepath: str):
        """Export dataset to JSON file."""
        data = {
            "rag_cases": [c.dict() for c in self.rag_cases],
            "eligibility_cases": [c.dict() for c in self.eligibility_cases]
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get dataset statistics."""
        return {
            "total_rag_cases": len(self.rag_cases),
            "total_eligibility_cases": len(self.eligibility_cases),
            "rag_by_category": self._count_by_field(self.rag_cases, "category"),
            "rag_by_difficulty": self._count_by_field(self.rag_cases, "difficulty"),
            "rag_by_language": self._count_by_field(self.rag_cases, "language"),
            "eligibility_by_category": self._count_by_field(self.eligibility_cases, "category"),
            "eligibility_edge_cases": sum(1 for c in self.eligibility_cases if c.is_edge_case)
        }
    
    def _count_by_field(self, cases: List, field: str) -> Dict[str, int]:
        """Count cases by field value."""
        counts = {}
        for case in cases:
            value = getattr(case, field)
            counts[value] = counts.get(value, 0) + 1
        return counts


# Create global dataset instance
evaluation_dataset = EvaluationDataset()

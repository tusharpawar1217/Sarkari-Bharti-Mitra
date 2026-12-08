"""
BharatGov AI - LLM Prompt Templates

Carefully crafted prompts for structured extraction from recruitment notices.
"""

# =============================================================================
# Structured Extraction Prompt
# =============================================================================

EXTRACTION_PROMPT = """You are an expert at extracting structured information from Indian government recruitment notifications.

Extract the following information from the recruitment notification text below. Follow these rules strictly:

1. **Use EXACT text from the document** - do not make up information
2. **If information is not found**, use null for that field
3. **For numbers**, extract as integers (remove commas, convert written numbers)
4. **For dates**, use YYYY-MM-DD format
5. **For category relaxations**, extract age relaxation in years as integers
6. **Be precise** - quality over completeness

Document Text:
{document_text}

Extract information in the following JSON format:

{{
  "organization": "Name of recruiting organization (e.g., UPSC, MPSC, SSC)",
  "advertisement_number": "Advertisement or notification number",
  "posts": ["List of post names"],
  "vacancies": {{
    "total": <total number of vacancies>,
    "general": <vacancies for general category>,
    "sc": <vacancies for SC>,
    "st": <vacancies for ST>,
    "obc": <vacancies for OBC>,
    "ews": <vacancies for EWS>,
    "pwbd": <vacancies for PwBD>,
    "ex_serviceman": <vacancies for ex-servicemen>
  }},
  "qualification": {{
    "degree_level": "Bachelor's/Master's/Diploma/etc.",
    "required_degrees": ["List of accepted degrees"],
    "streams": ["Acceptable streams/specializations"],
    "minimum_percentage": <minimum percentage if specified, else null>,
    "equivalent_degrees_accepted": true/false,
    "additional_requirements": "Any additional qualification requirements"
  }},
  "age_limit": {{
    "minimum_age": <minimum age in years>,
    "maximum_age": <maximum age in years>,
    "cutoff_date": "Date for age calculation (YYYY-MM-DD)",
    "relaxations": {{
      "SC": <age relaxation for SC in years>,
      "ST": <age relaxation for ST in years>,
      "OBC": <age relaxation for OBC in years>,
      "EWS": <age relaxation for EWS in years>,
      "PwBD": <age relaxation for PwBD in years>,
      "ExSM": <age relaxation for ex-servicemen in years>
    }}
  }},
  "fee": {{
    "general": <application fee for general in rupees>,
    "obc": <fee for OBC in rupees>,
    "sc_st": <fee for SC/ST in rupees>,
    "ews": <fee for EWS in rupees>,
    "pwbd": <fee for PwBD in rupees>,
    "female": <fee for female candidates in rupees>,
    "exemptions": "Description of fee exemptions"
  }},
  "important_dates": [
    {{
      "event": "Event name (e.g., Application Start, Last Date, Exam Date)",
      "date": "YYYY-MM-DD",
      "time": "Time if specified"
    }}
  ],
  "selection_process": {{
    "stages": ["List of selection stages in order"],
    "description": "Brief description of selection process"
  }},
  "application_link": "Online application URL",
  "official_website": "Official website URL"
}}

Output ONLY valid JSON. Do not include any explanatory text before or after the JSON.
"""


# =============================================================================
# Extraction Validation Prompt
# =============================================================================

VALIDATION_PROMPT = """You are validating extracted information from a recruitment notification.

Original Text (excerpt):
{document_excerpt}

Extracted Information:
{extracted_data}

Review the extraction and answer:

1. Is all information present in the original text? (yes/no)
2. Are the numbers accurate? (yes/no)
3. Are dates in correct format? (yes/no)
4. Any hallucinated information? (yes/no)
5. Confidence score (0.0 to 1.0):

If validation fails, provide corrections needed.

Format your response as:
{{
  "is_valid": true/false,
  "confidence": 0.0-1.0,
  "issues": ["List of issues found"],
  "corrections": {{"field": "corrected_value"}}
}}
"""


# =============================================================================
# Section-Specific Extraction Prompts
# =============================================================================

ELIGIBILITY_EXTRACTION_PROMPT = """Extract eligibility criteria from this text:

{text}

Extract:
- Nationality requirements
- Age limits
- Educational qualifications
- Experience requirements
- Other eligibility conditions

Output as JSON:
{{
  "nationality": "Required nationality",
  "age_min": <minimum age>,
  "age_max": <maximum age>,
  "qualification": "Brief qualification summary",
  "experience_required": true/false,
  "experience_years": <years if applicable>,
  "other_requirements": ["List of other requirements"]
}}
"""


VACANCY_EXTRACTION_PROMPT = """Extract vacancy details from this text:

{text}

Look for:
- Post names
- Total vacancies
- Category-wise breakdown (UR/General, SC, ST, OBC, EWS, PwBD)
- Reservation percentages

Output as JSON:
{{
  "posts": ["Post names"],
  "total_vacancies": <total>,
  "breakdown": {{
    "UR": <unreserved/general>,
    "SC": <sc vacancies>,
    "ST": <st vacancies>,
    "OBC": <obc vacancies>,
    "EWS": <ews vacancies>,
    "PwBD": <pwbd vacancies>
  }},
  "reservation_percentages": {{
    "SC": <percentage>,
    "ST": <percentage>,
    "OBC": <percentage>
  }}
}}
"""


AGE_EXTRACTION_PROMPT = """Extract age limit and relaxation details from this text:

{text}

Extract:
- Minimum age
- Maximum age
- Age calculation cutoff date
- Age relaxations for different categories

Output as JSON:
{{
  "minimum_age": <min age>,
  "maximum_age": <max age for general category>,
  "cutoff_date": "YYYY-MM-DD",
  "relaxations": {{
    "SC": <years>,
    "ST": <years>,
    "OBC": <years>,
    "EWS": <years>,
    "PwBD": <years>,
    "ExSM": <years>
  }},
  "special_provisions": "Any special age provisions"
}}
"""


DATES_EXTRACTION_PROMPT = """Extract all important dates from this text:

{text}

Look for:
- Application opening/start date
- Application closing/last date
- Exam/test date
- Interview date
- Result date
- Document verification date

Output as JSON array:
[
  {{
    "event": "Event name",
    "date": "YYYY-MM-DD",
    "time": "HH:MM if specified",
    "is_tentative": true/false
  }}
]
"""


# =============================================================================
# Fallback Extraction Prompt (Simple)
# =============================================================================

SIMPLE_EXTRACTION_PROMPT = """Extract key information from this recruitment notice:

{text}

Provide:
1. Organization name
2. Post name(s)
3. Number of vacancies
4. Minimum qualification
5. Age limit
6. Last date to apply

Format as simple JSON with these exact keys.
"""


# =============================================================================
# Helper Function to Format Prompts
# =============================================================================

def format_extraction_prompt(document_text: str, max_length: int = 8000) -> str:
    """
    Format extraction prompt with document text.
    
    Args:
        document_text: Full or partial document text
        max_length: Maximum length of text to include
        
    Returns:
        Formatted prompt
    """
    # Truncate if too long
    if len(document_text) > max_length:
        document_text = document_text[:max_length] + "\n\n[... text truncated ...]"
    
    return EXTRACTION_PROMPT.format(document_text=document_text)


def format_section_prompt(section_type: str, text: str) -> str:
    """
    Format section-specific extraction prompt.
    
    Args:
        section_type: Type of section (eligibility, vacancy, age, dates)
        text: Section text
        
    Returns:
        Formatted prompt
    """
    prompts = {
        'eligibility': ELIGIBILITY_EXTRACTION_PROMPT,
        'vacancy': VACANCY_EXTRACTION_PROMPT,
        'age': AGE_EXTRACTION_PROMPT,
        'dates': DATES_EXTRACTION_PROMPT,
    }
    
    prompt_template = prompts.get(section_type, SIMPLE_EXTRACTION_PROMPT)
    return prompt_template.format(text=text)

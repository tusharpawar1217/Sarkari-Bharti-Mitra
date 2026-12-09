# BharatGov AI - API Documentation

**Version:** 1.0.0  
**Base URL:** `http://localhost:8000` (Development) / `https://api.bharatgov-ai.com` (Production)  
**Last Updated:** December 9, 2026

---

## Table of Contents

1. [Authentication](#authentication)
2. [Base URL & Versioning](#base-url--versioning)
3. [Response Format](#response-format)
4. [Error Handling](#error-handling)
5. [Rate Limiting](#rate-limiting)
6. [Endpoints](#endpoints)
   - [Health Check](#health-check)
   - [Document Ingestion](#document-ingestion)
   - [Data Extraction](#data-extraction)
   - [Chat/Q&A](#chatqa)
   - [Eligibility Checking](#eligibility-checking)
7. [Data Models](#data-models)
8. [Examples](#examples)
9. [SDKs & Libraries](#sdks--libraries)

---

## Authentication

### API Key Authentication (Optional)

For public endpoints, no authentication is required. For private deployments:

```http
Authorization: Bearer YOUR_API_KEY
```

**Example:**
```bash
curl -H "Authorization: Bearer YOUR_API_KEY" \
     https://api.bharatgov-ai.com/api/v1/health
```

---

## Base URL & Versioning

### Base URLs

| Environment | URL |
|-------------|-----|
| Development | `http://localhost:8000` |
| Staging | `https://staging-api.bharatgov-ai.com` |
| Production | `https://api.bharatgov-ai.com` |

### API Versioning

All endpoints are versioned: `/api/v1/...`

**Current Version:** `v1`

---

## Response Format

### Success Response

```json
{
  "success": true,
  "data": { ... },
  "message": "Operation successful",
  "timestamp": "2026-12-09T10:00:00Z"
}
```

### Error Response

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": { ... }
  },
  "timestamp": "2026-12-09T10:00:00Z"
}
```

---

## Error Handling

### HTTP Status Codes

| Status Code | Meaning |
|-------------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Invalid API key |
| 404 | Not Found - Resource doesn't exist |
| 413 | Payload Too Large - File size exceeded |
| 422 | Unprocessable Entity - Validation error |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error |
| 503 | Service Unavailable - LLM API down |

### Error Codes

| Code | Description |
|------|-------------|
| `INVALID_FILE_TYPE` | File must be PDF |
| `FILE_TOO_LARGE` | File exceeds size limit |
| `DOCUMENT_NOT_FOUND` | Document ID doesn't exist |
| `EXTRACTION_FAILED` | LLM extraction error |
| `VALIDATION_ERROR` | Input validation failed |
| `LLM_API_ERROR` | LLM provider error |
| `DATABASE_ERROR` | Database connection error |

**Example Error:**
```json
{
  "success": false,
  "error": {
    "code": "FILE_TOO_LARGE",
    "message": "File size exceeds maximum limit of 10 MB",
    "details": {
      "file_size": 15728640,
      "max_size": 10485760
    }
  },
  "timestamp": "2026-12-09T10:00:00Z"
}
```

---

## Rate Limiting

**Default Limits:**
- 100 requests per minute per IP
- 1000 requests per hour per IP

**Headers:**
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1670580000
```

**Rate Limit Exceeded:**
```json
{
  "success": false,
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Too many requests. Please try again in 60 seconds.",
    "details": {
      "retry_after": 60
    }
  }
}
```

---

## Endpoints

### Health Check

#### GET /api/v1/health

Check API health and system status.

**Parameters:** None

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "database_connected": true,
  "llm_provider": "groq",
  "timestamp": "2026-12-09T10:00:00Z"
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/health
```

---

### Document Ingestion

#### POST /api/v1/ingestion/upload

Upload a recruitment PDF for processing.

**Content-Type:** `multipart/form-data`

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `file` | File | Yes | PDF file (max 10 MB) |
| `language_hint` | String | No | Language hint: `en`, `hi`, `mr` |

**Response:**
```json
{
  "success": true,
  "data": {
    "document_id": "doc_abc123xyz",
    "filename": "upsc_civil_services_2024.pdf",
    "page_count": 15,
    "file_size_bytes": 2458624,
    "detected_language": "en",
    "processing_status": "completed",
    "uploaded_at": "2026-12-09T10:00:00Z"
  }
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/ingestion/upload \
  -F "file=@recruitment.pdf" \
  -F "language_hint=en"
```

**Error Examples:**

*File too large:*
```json
{
  "success": false,
  "error": {
    "code": "FILE_TOO_LARGE",
    "message": "File size exceeds 10 MB limit"
  }
}
```

*Invalid file type:*
```json
{
  "success": false,
  "error": {
    "code": "INVALID_FILE_TYPE",
    "message": "Only PDF files are supported"
  }
}
```

---

### Data Extraction

#### POST /api/v1/extraction/extract/{document_id}

Extract structured data from uploaded PDF using LLM.

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `document_id` | String | Yes | Document ID from upload |

**Response:**
```json
{
  "success": true,
  "data": {
    "document_id": "doc_abc123xyz",
    "organization": "UPSC",
    "advertisement_number": "01/2024",
    "website": "https://upsc.gov.in",
    "posts": [
      "Civil Services (IAS/IPS/IFS)",
      "Engineering Services"
    ],
    "vacancies": {
      "total": 1000,
      "unreserved": 450,
      "sc": 150,
      "st": 75,
      "obc": 270,
      "ews": 100,
      "pwd": 40
    },
    "qualification": {
      "level": "bachelor",
      "field": "Any Discipline",
      "percentage_required": null,
      "experience_required": false
    },
    "age_limit": {
      "minimum": 21,
      "maximum": 32,
      "relaxations": {
        "sc_st": 5,
        "obc": 3,
        "pwd": 10,
        "ex_serviceman": 5
      }
    },
    "fees": {
      "general": 100,
      "obc": 100,
      "sc_st": 0,
      "women": 0,
      "pwd": 0,
      "currency": "INR"
    },
    "important_dates": {
      "application_start": "2024-02-15",
      "application_end": "2024-03-15",
      "exam_date": "2024-06-02",
      "result_date": "2024-08-01"
    },
    "selection_process": [
      "Preliminary Examination",
      "Main Examination",
      "Personal Interview"
    ],
    "application_link": "https://upsconline.nic.in",
    "confidence_score": 0.95,
    "extracted_at": "2026-12-09T10:05:00Z"
  }
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/extraction/extract/doc_abc123xyz
```

**Error:**
```json
{
  "success": false,
  "error": {
    "code": "EXTRACTION_FAILED",
    "message": "Failed to extract data from document",
    "details": {
      "reason": "LLM API timeout"
    }
  }
}
```

---

### Chat/Q&A

#### POST /api/v1/chat/ask

Ask questions about uploaded document using RAG.

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "query": "What is the age limit?",
  "document_id": "doc_abc123xyz",
  "language": "en",
  "include_citations": true
}
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | String | Yes | Question to ask |
| `document_id` | String | Yes | Document ID |
| `language` | String | No | Response language: `en`, `hi`, `mr` (default: `en`) |
| `include_citations` | Boolean | No | Include source citations (default: `true`) |

**Response:**
```json
{
  "success": true,
  "data": {
    "query": "What is the age limit?",
    "answer": "The age limit is 21-32 years for general category candidates. SC/ST candidates get 5 years relaxation (up to 37 years), OBC candidates get 3 years relaxation (up to 35 years), and PwBD candidates get 10 years relaxation.",
    "citations": [
      {
        "section": "Section 2.1: Age Eligibility",
        "text": "Candidates must be between 21 and 32 years as on 1st August 2024.",
        "page": 3
      },
      {
        "section": "Table 2: Age Relaxations",
        "text": "SC/ST: 5 years, OBC: 3 years, PwBD: 10 years",
        "page": 4
      }
    ],
    "confidence": 0.95,
    "language": "en",
    "response_time_ms": 1234
  }
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/chat/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the age limit?",
    "document_id": "doc_abc123xyz",
    "language": "en"
  }'
```

**Hindi Example:**
```bash
curl -X POST http://localhost:8000/api/v1/chat/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "आयु सीमा क्या है?",
    "document_id": "doc_abc123xyz",
    "language": "hi"
  }'
```

**Response (Hindi):**
```json
{
  "success": true,
  "data": {
    "query": "आयु सीमा क्या है?",
    "answer": "सामान्य वर्ग के उम्मीदवारों के लिए आयु सीमा 21-32 वर्ष है। SC/ST को 5 वर्ष (37 तक), OBC को 3 वर्ष (35 तक), और PwBD को 10 वर्ष की छूट मिलती है।",
    "citations": [ ... ],
    "confidence": 0.93,
    "language": "hi"
  }
}
```

---

### Eligibility Checking

#### POST /api/v1/eligibility/check

Check candidate eligibility for a job.

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "profile_data": {
    "name": "Amit Kumar",
    "date_of_birth": "1996-05-15",
    "gender": "male",
    "category": "obc",
    "is_pwd": false,
    "disability_type": "none",
    "qualifications": [
      {
        "level": "bachelors",
        "field": "Engineering",
        "institution": "IIT Delhi",
        "year_of_completion": 2018,
        "percentage": 75.5
      }
    ],
    "work_experience_years": 4.0,
    "domicile_state": "Maharashtra",
    "is_ex_serviceman": false
  },
  "rules_data": {
    "job_title": "Junior Engineer",
    "job_code": "JE-2024-001",
    "age_rule": {
      "min_age": 21,
      "max_age": 30,
      "reference_date": "2024-08-01"
    },
    "qualification_rule": {
      "required_level": "bachelors",
      "required_fields": ["Engineering"],
      "allow_higher": true
    },
    "experience_rule": {
      "min_years": 2.0
    }
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "eligible": true,
    "confidence": 0.95,
    "summary": "You are ELIGIBLE for this position with high confidence.",
    "rule_results": [
      {
        "rule_type": "age",
        "passed": true,
        "reason": "Age 28 is within limit 21-33 (30 + 3 years OBC relaxation)",
        "details": {
          "current_age": 28,
          "min_age": 21,
          "max_age": 30,
          "relaxation": 3,
          "effective_max_age": 33
        }
      },
      {
        "rule_type": "qualification",
        "passed": true,
        "reason": "B.E. in Engineering meets requirement",
        "details": {
          "required": "Bachelor's in Engineering",
          "has": "B.E. Engineering"
        }
      },
      {
        "rule_type": "experience",
        "passed": true,
        "reason": "4 years experience meets 2 years requirement",
        "details": {
          "required": 2.0,
          "has": 4.0
        }
      }
    ],
    "recommendations": [
      "Apply before deadline: 15th March 2024",
      "Keep OBC NCL certificate ready (must be within 1 year)",
      "Application fee: ₹100",
      "Prepare documents: Degree certificate, Experience certificates"
    ],
    "missing_requirements": [],
    "checked_at": "2026-12-09T10:10:00Z"
  }
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/eligibility/check \
  -H "Content-Type: application/json" \
  -d @eligibility_request.json
```

**Not Eligible Response:**
```json
{
  "success": true,
  "data": {
    "eligible": false,
    "confidence": 0.92,
    "summary": "You are NOT ELIGIBLE for this position.",
    "rule_results": [
      {
        "rule_type": "age",
        "passed": false,
        "reason": "Age 35 exceeds maximum limit of 33 (30 + 3 OBC relaxation)",
        "details": {
          "current_age": 35,
          "effective_max_age": 33
        }
      },
      {
        "rule_type": "qualification",
        "passed": true,
        "reason": "Qualification meets requirement"
      }
    ],
    "recommendations": [
      "You exceed age limit by 2 years",
      "Look for jobs with higher age limits",
      "Consider positions with age limit up to 40 years"
    ],
    "missing_requirements": ["Age within limit"]
  }
}
```

---

#### POST /api/v1/eligibility/check-multiple

Check eligibility for multiple jobs at once.

**Request Body:**
```json
{
  "profile_data": { ... },
  "jobs": [
    {
      "job_title": "Engineer",
      "rules_data": { ... }
    },
    {
      "job_title": "Assistant",
      "rules_data": { ... }
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "results": [
      {
        "job_title": "Engineer",
        "eligible": true,
        "confidence": 0.95,
        "summary": "ELIGIBLE"
      },
      {
        "job_title": "Assistant",
        "eligible": false,
        "confidence": 0.88,
        "summary": "NOT ELIGIBLE - Qualification mismatch"
      }
    ],
    "summary": {
      "total_jobs": 2,
      "eligible_count": 1,
      "not_eligible_count": 1
    }
  }
}
```

---

## Data Models

### Document Model

```typescript
interface Document {
  document_id: string;
  filename: string;
  page_count: number;
  file_size_bytes: number;
  detected_language: "en" | "hi" | "mr";
  processing_status: "pending" | "processing" | "completed" | "failed";
  uploaded_at: string;  // ISO 8601 timestamp
}
```

### Extraction Model

```typescript
interface Extraction {
  document_id: string;
  organization: string;
  advertisement_number?: string;
  website?: string;
  posts: string[];
  vacancies: {
    total: number;
    unreserved?: number;
    sc?: number;
    st?: number;
    obc?: number;
    ews?: number;
    pwd?: number;
  };
  qualification: {
    level: "high_school" | "intermediate" | "diploma" | "bachelors" | "masters" | "doctorate";
    field: string;
    percentage_required?: number;
    experience_required: boolean;
  };
  age_limit: {
    minimum: number;
    maximum: number;
    relaxations?: {
      sc_st?: number;
      obc?: number;
      pwd?: number;
      ex_serviceman?: number;
    };
  };
  fees: {
    general: number;
    obc?: number;
    sc_st?: number;
    women?: number;
    pwd?: number;
    currency: string;
  };
  important_dates: {
    application_start?: string;
    application_end?: string;
    exam_date?: string;
    result_date?: string;
  };
  selection_process: string[];
  application_link?: string;
  confidence_score: number;
  extracted_at: string;
}
```

### CandidateProfile Model

```typescript
interface CandidateProfile {
  name: string;
  date_of_birth: string;  // YYYY-MM-DD
  gender: "male" | "female" | "other";
  category: "general" | "sc" | "st" | "obc" | "ews";
  is_pwd: boolean;
  disability_type?: "none" | "blindness" | "hearing" | "locomotor" | "intellectual" | "mental" | "multiple";
  disability_percentage?: number;
  qualifications: Qualification[];
  work_experience_years: number;
  domicile_state?: string;
  is_ex_serviceman: boolean;
  ex_serviceman_service_years?: number;
}

interface Qualification {
  level: "high_school" | "intermediate" | "diploma" | "bachelors" | "masters" | "doctorate";
  field: string;
  institution: string;
  year_of_completion: number;
  percentage: number;
}
```

### EligibilityResult Model

```typescript
interface EligibilityResult {
  eligible: boolean;
  confidence: number;  // 0.0 to 1.0
  summary: string;
  rule_results: RuleResult[];
  recommendations: string[];
  missing_requirements: string[];
  checked_at: string;
}

interface RuleResult {
  rule_type: "age" | "qualification" | "experience" | "domicile" | "category" | "disability" | "gender";
  passed: boolean;
  reason: string;
  details: any;
}
```

---

## Examples

### Complete Workflow Example (Python)

```python
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

# Step 1: Upload PDF
with open("recruitment.pdf", "rb") as f:
    files = {"file": f}
    data = {"language_hint": "en"}
    response = requests.post(f"{BASE_URL}/ingestion/upload", files=files, data=data)
    document_id = response.json()["data"]["document_id"]
    print(f"Uploaded: {document_id}")

# Step 2: Extract Data
response = requests.post(f"{BASE_URL}/extraction/extract/{document_id}")
extraction = response.json()["data"]
print(f"Organization: {extraction['organization']}")
print(f"Age Limit: {extraction['age_limit']['minimum']}-{extraction['age_limit']['maximum']}")

# Step 3: Ask Question
query_data = {
    "query": "What is the age limit?",
    "document_id": document_id,
    "language": "en"
}
response = requests.post(f"{BASE_URL}/chat/ask", json=query_data)
answer = response.json()["data"]["answer"]
print(f"Answer: {answer}")

# Step 4: Check Eligibility
eligibility_data = {
    "profile_data": {
        "name": "Test User",
        "date_of_birth": "1996-05-15",
        "gender": "male",
        "category": "general",
        "is_pwd": False,
        "disability_type": "none",
        "qualifications": [{
            "level": "bachelors",
            "field": "Engineering",
            "institution": "Test University",
            "year_of_completion": 2018,
            "percentage": 75.0
        }],
        "work_experience_years": 3.0,
        "is_ex_serviceman": False
    },
    "rules_data": {
        "job_title": "Engineer",
        "age_rule": {
            "min_age": extraction['age_limit']['minimum'],
            "max_age": extraction['age_limit']['maximum']
        },
        "qualification_rule": {
            "required_level": "bachelors",
            "required_fields": ["Engineering"]
        }
    }
}
response = requests.post(f"{BASE_URL}/eligibility/check", json=eligibility_data)
result = response.json()["data"]
print(f"Eligible: {result['eligible']}")
print(f"Confidence: {result['confidence']}")
```

### JavaScript/Node.js Example

```javascript
const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');

const BASE_URL = 'http://localhost:8000/api/v1';

async function main() {
  // Upload PDF
  const form = new FormData();
  form.append('file', fs.createReadStream('recruitment.pdf'));
  form.append('language_hint', 'en');
  
  const uploadResponse = await axios.post(
    `${BASE_URL}/ingestion/upload`,
    form,
    { headers: form.getHeaders() }
  );
  
  const documentId = uploadResponse.data.data.document_id;
  console.log(`Uploaded: ${documentId}`);
  
  // Extract Data
  const extractResponse = await axios.post(
    `${BASE_URL}/extraction/extract/${documentId}`
  );
  
  const extraction = extractResponse.data.data;
  console.log(`Organization: ${extraction.organization}`);
  
  // Ask Question
  const chatResponse = await axios.post(`${BASE_URL}/chat/ask`, {
    query: 'What is the age limit?',
    document_id: documentId,
    language: 'en'
  });
  
  console.log(`Answer: ${chatResponse.data.data.answer}`);
}

main();
```

---

## SDKs & Libraries

### Official SDKs
- **Python:** [Coming Soon]
- **JavaScript/TypeScript:** [Coming Soon]
- **Java:** [Coming Soon]

### Community SDKs
- None yet - Be the first contributor!

---

## Swagger/OpenAPI

Interactive API documentation available at:

**Development:** http://localhost:8000/docs  
**Production:** https://api.bharatgov-ai.com/docs

**Features:**
- Try endpoints directly
- View request/response schemas
- Download OpenAPI spec

---

## Changelog

### v1.0.0 (2026-12-09)
- Initial release
- Document upload & extraction
- Chat/Q&A with RAG
- Eligibility checking
- Multilingual support (en/hi/mr)

---

## Support

**Issues:** https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/issues  
**Email:** api@bharatgov-ai.com  
**Documentation:** https://docs.bharatgov-ai.com

---

**Last Updated:** December 9, 2026  
**API Version:** 1.0.0


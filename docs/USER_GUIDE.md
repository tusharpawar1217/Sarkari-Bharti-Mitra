# BharatGov AI - User Guide

**For Job Seekers & Candidates**  
**Version:** 1.0.0  
**Last Updated:** December 9, 2026

---

## Table of Contents

1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Upload PDF](#upload-pdf)
4. [View Extracted Data](#view-extracted-data)
5. [Ask Questions](#ask-questions)
6. [Check Eligibility](#check-eligibility)
7. [View Reports](#view-reports)
8. [Download Calendar](#download-calendar)
9. [Language Support](#language-support)
10. [Troubleshooting](#troubleshooting)

---

## Introduction

### What is BharatGov AI?

BharatGov AI (Sarkari Bharti Mitra) is an AI-powered platform that helps you:
- 📄 Extract information from government job PDFs
- 🤖 Ask questions about job requirements
- ✅ Check your eligibility automatically
- 📊 Get personalized reports
- 📅 Track important dates with calendar
- 🌐 Use in your preferred language (English/Hindi/Marathi)

### Who is it for?

- Job seekers looking for government positions
- Students preparing for competitive exams
- People confused about eligibility criteria
- Anyone who wants quick answers from recruitment PDFs

---

## Getting Started

### Step 1: Access the Platform

**Option 1: Web Browser**
```
URL: http://localhost:3000  (Local)
URL: https://bharatgov-ai.vercel.app  (Production)
```

**Option 2: Mobile Browser**
- Same URLs work on mobile devices
- Responsive design adapts to your screen

### Step 2: Choose Your Language

Click the language selector in the top-right corner:
- 🇬🇧 **English**
- 🇮🇳 **हिंदी (Hindi)**
- 🇮🇳 **मराठी (Marathi)**

All content, buttons, and messages will switch to your selected language.

---

## Upload PDF

### Step 1: Prepare Your PDF

**What PDFs work?**
- ✅ Government job notifications
- ✅ Recruitment advertisements
- ✅ Exam notifications
- ✅ Official PDFs from UPSC, SSC, RRB, etc.

**File Requirements:**
- Format: PDF only
- Size: Maximum 10 MB
- Language: English, Hindi, or Marathi

### Step 2: Upload Process

1. **Click "Upload PDF" button** or **drag & drop** PDF file
2. Select language hint (optional but recommended)
   - Choose the main language of your PDF
3. Wait for upload to complete
4. See success message with document ID

**Upload Screen:**
```
┌─────────────────────────────────────┐
│  📄 Upload Recruitment PDF          │
├─────────────────────────────────────┤
│                                     │
│    Drag & Drop PDF here            │
│         or                          │
│    [Choose File]                   │
│                                     │
│  Language:  [English ▼]            │
│                                     │
│  [Upload Document]                 │
└─────────────────────────────────────┘
```

**What Happens Next?**
- PDF is processed (text extraction + OCR)
- Tables are detected and parsed
- Document is analyzed for sections
- Takes 5-10 seconds for typical PDF

### Step 3: Verify Upload

You'll see:
- ✅ Document ID (e.g., `doc_12345`)
- ✅ Filename
- ✅ Number of pages
- ✅ Detected language
- ✅ Processing status

---

## View Extracted Data

### What Gets Extracted?

**Organization Details:**
- Organization name (e.g., "UPSC")
- Advertisement number
- Website

**Job Posts:**
- Position names
- Number of vacancies
- Category-wise distribution (UR/SC/ST/OBC/EWS/PwBD)

**Qualifications:**
- Required degree level
- Field of study
- Percentage requirements
- Experience needed

**Age Limits:**
- Minimum age
- Maximum age
- Relaxations for categories

**Application Fees:**
- General category fee
- Reserved category fee
- Payment modes

**Important Dates:**
- Application start date
- Application end date
- Exam date
- Result date

**Selection Process:**
- Written exam details
- Interview/practical
- Final selection

### Viewing Options

**Card View (Default):**
- Clean, organized cards
- Color-coded sections
- Easy to read

**JSON View:**
- Raw structured data
- For technical users
- Copy-paste friendly

**Download:**
- Save as JSON file
- Use for reference
- Share with others

---

## Ask Questions

### How to Use Chat

1. **Click "Ask Question" tab**
2. **Type your question** in the input box
3. **Press Enter** or click "Send"
4. **Wait for response** (3-5 seconds)

**Example Questions:**

**English:**
```
"What is the age limit?"
"Am I eligible if I'm 28 years old and OBC?"
"What documents do I need for SC category?"
"When is the application deadline?"
"How many vacancies are there?"
```

**Hindi:**
```
"आयु सीमा क्या है?"
"क्या मैं 28 साल का OBC उम्मीदवार पात्र हूं?"
"SC वर्ग के लिए कौन से दस्तावेज चाहिए?"
"आवेदन की अंतिम तिथि क्या है?"
"कितने पद हैं?"
```

**Marathi:**
```
"वय मर्यादा काय आहे?"
"मी 28 वर्षांचा OBC उमेदवार पात्र आहे का?"
"SC वर्गासाठी कोणती कागदपत्रे लागतात?"
"अर्ज करण्याची शेवटची तारीख कोणती?"
"किती जागा आहेत?"
```

### Understanding Answers

**Answer Structure:**
1. **Direct Answer** - Quick, clear response
2. **Citations** - Source references (e.g., "Section 2.1")
3. **Confidence Score** - How sure the AI is (0-100%)

**Example Response:**
```
❓ Question: "What is the age limit?"

💬 Answer:
"The age limit is 21-32 years for general category candidates. 
SC/ST candidates get 5 years relaxation, OBC get 3 years."

📚 Citations:
- Section 2.1: Age Eligibility Criteria
- Table 1: Age Relaxations

✅ Confidence: 95%
```

### Tips for Better Answers

✅ **DO:**
- Ask specific questions
- Use simple language
- Mention your category if asking about eligibility
- Ask one question at a time

❌ **DON'T:**
- Ask multiple questions together
- Use vague terms
- Ask about documents not in the PDF
- Expect legal advice

---

## Check Eligibility

### Create Your Profile

**Required Information:**

**Personal Details:**
- Full name
- Date of birth
- Gender (Male/Female/Other)
- Category (General/SC/ST/OBC/EWS)

**Disability (if applicable):**
- PwBD status (Yes/No)
- Disability type (Blindness/Hearing/Locomotor/etc.)
- Percentage of disability (must be ≥40%)

**Educational Qualifications:**
- Highest degree (10th/12th/Bachelor's/Master's/PhD)
- Field of study (Engineering/Arts/Commerce/Science)
- Institution name
- Year of completion
- Percentage/Grade

**Experience:**
- Total work experience (in years)
- Relevant to the post (optional)

**Domicile:**
- State of domicile (for state-level exams)

**Ex-Serviceman:**
- Yes/No
- Service period (if yes)

### Check Eligibility Process

1. **Fill your profile** (one-time, can be reused)
2. **Select job/exam** to check against
3. **Click "Check Eligibility"**
4. **Wait for result** (1-2 seconds)

### Understanding Results

**Eligible ✅**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ YOU ARE ELIGIBLE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Confidence: 95%

✅ Age: 28 years (Within limit: 21-35 with OBC relaxation)
✅ Qualification: B.E. Computer Science (Required: Bachelor's)
✅ Experience: 4 years (Required: 2+ years)

📋 Recommendations:
1. Apply before deadline: 15th March 2024
2. Keep these documents ready:
   - OBC certificate (NCL - must be within 1 year)
   - Degree certificate
   - Experience certificates
3. Application fee: ₹100 (OBC category)
```

**Not Eligible ❌**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
❌ NOT ELIGIBLE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Confidence: 92%

❌ Age: 35 years (Exceeds limit: 21-32 even with relaxation)
✅ Qualification: B.A. (Required: Bachelor's)
✅ Experience: 5 years (Required: 2+ years)

📋 Recommendations:
1. You exceed the age limit by 3 years
2. Look for jobs with higher age limits
3. Consider applying for posts with:
   - Age limit up to 40 years
   - Your qualification (Arts)
```

**Edge Case ⚠️**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ BORDERLINE CASE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Confidence: 75%

⚠️ Age: 32 years (At exact maximum limit)
✅ Qualification: B.Sc. (Required: Bachelor's)
✅ Experience: 3 years (Required: 2+ years)

📋 Recommendations:
1. You are at the age boundary - apply carefully
2. Verify your age calculation as on 1st August 2024
3. If you turn 33 before 1st August, you're not eligible
4. Double-check the notification for exact cutoff date
```

### Age Relaxations Explained

**Standard Relaxations (Central Government):**

| Category | Relaxation | Example |
|----------|------------|---------|
| General | 0 years | Max age: 32 → 32 |
| OBC | +3 years | Max age: 32 → 35 |
| SC/ST | +5 years | Max age: 32 → 37 |
| PwBD (General) | +10 years | Max age: 32 → 42 |
| PwBD (OBC) | +13 years | Max age: 32 → 45 |
| PwBD (SC/ST) | +15 years | Max age: 32 → 47 |
| Ex-serviceman | +5 years | Max age: 32 → 37 |

**Note:** Relaxations are cumulative for PwBD + Category.

---

## View Reports

### Report Types

**1. HTML Report (Web View)**
- Professional design
- Color-coded sections
- Print-friendly
- Easy to read

**2. PDF Report (Download)**
- Portable format
- Share via email
- Official look
- Printable

**3. JSON Report (Technical)**
- Machine-readable
- For developers
- API integration

**4. Markdown Report (Text)**
- Plain text format
- Copy-paste friendly
- Universal compatibility

### Report Contents

**Single Job Report:**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ELIGIBILITY REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Candidate: Amit Kumar
Date: 9th December 2026

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ ELIGIBLE (Confidence: 95%)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Job: Junior Engineer
Organization: UPSC
Advertisement: 01/2024

CANDIDATE INFORMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Name: Amit Kumar
Age: 28 years (DOB: 15/05/1996)
Category: OBC
Gender: Male
Qualification: B.E. Computer Science
Experience: 4 years

ELIGIBILITY CRITERIA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Age: 28 (Required: 21-35 with relaxation)
✅ Qualification: B.E. (Required: Bachelor's in Engineering)
✅ Experience: 4 years (Required: 2+ years)
✅ Domicile: Maharashtra (Required: All India)

RECOMMENDATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Apply before: 15th March 2024
2. Documents needed:
   - OBC NCL certificate (within 1 year)
   - Degree certificate (B.E.)
   - Experience certificates (4 years)
3. Application fee: ₹100 (OBC)
4. Prepare for: Written Exam + Interview

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Generated by BharatGov AI
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**Multiple Jobs Report:**
- Compare eligibility across jobs
- Sorted by eligibility status
- Quick overview table
- Detailed breakdown for each

### Download Report

1. **Click "Download Report" button**
2. **Choose format:**
   - HTML (for viewing)
   - PDF (for sharing)
   - JSON (for data)
   - Markdown (for text)
3. **Save to your device**

---

## Download Calendar

### Calendar Features

**What's Included:**
- 📅 Application opening date
- ⏰ Application deadline (with reminders)
- 📝 Exam date
- 🔔 7-day advance warning

**Reminders:**
- 7 days before deadline
- 3 days before exam
- 1 day before deadline

### How to Download

1. **Click "Download Calendar"** button
2. **Save `.ics` file** to your device
3. **Import to your calendar app:**
   - **Google Calendar:** Import & Subscribe
   - **Outlook:** File → Import
   - **Apple Calendar:** File → Import
   - **Any calendar app** that supports iCalendar format

### After Import

You'll see:
```
📋 Application Opens: UPSC Civil Services 2024
   Date: 15th Feb 2024

⏰ Last Date to Apply: UPSC Civil Services 2024
   Date: 15th March 2024
   Reminder: 8th March (7 days before)
   Reminder: 14th March (1 day before)

📝 Exam Date: UPSC Civil Services 2024
   Date: 2nd June 2024
   Reminder: 30th May (3 days before)
```

---

## Language Support

### Switching Languages

**Desktop:**
- Click language dropdown (top-right)
- Select: English / हिंदी / मराठी

**Mobile:**
- Tap hamburger menu
- Select language

### What Changes?

✅ **All UI text** - Buttons, labels, messages
✅ **Question answering** - Ask in your language, get answer in same language
✅ **Report content** - Generated in your language
✅ **Error messages** - Helpful messages in your language

### Language Support by Feature

| Feature | English | Hindi | Marathi |
|---------|---------|-------|---------|
| Upload PDF | ✅ | ✅ | ✅ |
| View Data | ✅ | ✅ | ✅ |
| Ask Questions | ✅ | ✅ | ✅ |
| Check Eligibility | ✅ | ✅ | ✅ |
| Reports | ✅ | ✅ | ✅ |
| Calendar | ✅ | ✅ | ✅ |

**PDF Language:**
- English PDFs: Fully supported ✅
- Hindi PDFs: OCR + Translation ✅
- Marathi PDFs: OCR + Translation ✅
- Mixed language: Automatic detection ✅

---

## Troubleshooting

### Upload Issues

**Problem:** PDF upload fails

**Solutions:**
1. Check file size (must be <10 MB)
2. Verify it's a PDF file
3. Try re-uploading
4. Check internet connection
5. Use different browser

---

**Problem:** "OCR failed" error

**Solutions:**
1. PDF might be corrupted - try opening it first
2. PDF might be image-only - OCR takes longer, wait
3. PDF might be encrypted - remove encryption
4. Try uploading a different PDF

---

### Question Answering Issues

**Problem:** No answer or "I don't know"

**Solutions:**
1. Rephrase your question more specifically
2. Verify the information is in the uploaded PDF
3. Try asking in simpler language
4. Check if PDF was processed successfully

---

**Problem:** Wrong answer

**Solutions:**
1. Check citations - are they relevant?
2. Verify confidence score (<70% = uncertain)
3. Cross-check with original PDF
4. Report the issue if persistent

---

### Eligibility Check Issues

**Problem:** "Not eligible" but I think I am

**Solutions:**
1. Verify your age calculation (reference date matters)
2. Check if you entered correct category
3. Verify relaxation rules apply to you
4. Review the detailed breakdown
5. Contact support with your details

---

**Problem:** Confidence score is low (<80%)

**Solutions:**
1. This is a borderline case
2. Manually verify eligibility from PDF
3. Check age calculation carefully
4. Verify document requirements
5. Seek confirmation from recruitment authority

---

### General Issues

**Problem:** Slow performance

**Solutions:**
1. Check internet speed
2. Close other tabs/apps
3. Clear browser cache
4. Use incognito/private mode
5. Try different browser

---

**Problem:** Mobile display issues

**Solutions:**
1. Rotate to landscape mode
2. Zoom in/out for better view
3. Use desktop mode in browser
4. Update browser to latest version

---

## Tips for Best Results

### Upload Tips
✅ Upload official PDFs from government websites
✅ Use high-quality PDFs (not scanned with poor quality)
✅ Select correct language hint
✅ Wait for processing to complete

### Question Tips
✅ Ask specific questions
✅ Use simple language
✅ Mention your category when relevant
✅ Check citations for accuracy

### Eligibility Tips
✅ Enter accurate information
✅ Keep documents ready for verification
✅ Check age as on reference date
✅ Verify category certificate validity

---

## Privacy & Security

### Your Data
- ✅ Encrypted transmission (HTTPS)
- ✅ Secure storage
- ✅ No sharing with third parties
- ✅ Delete data option available

### What We Store
- Uploaded PDFs (temporarily)
- Extracted data
- Your profile (if created)
- Chat history (for improvement)

### What We DON'T Store
- ❌ Payment information
- ❌ Aadhaar/PAN details
- ❌ Sensitive personal documents

---

## Support & Help

### Need Help?

**Email:** support@bharatgov-ai.com  
**GitHub Issues:** https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/issues  
**Response Time:** 24-48 hours

### Report a Bug

Include:
1. What you were doing
2. What went wrong
3. Screenshot (if possible)
4. Browser and device info

### Request a Feature

We love suggestions! Tell us:
1. What feature you need
2. Why it would help
3. How you'd use it

---

## Frequently Asked Questions (FAQ)

**Q: Is this service free?**  
A: Yes, completely free for job seekers.

**Q: Can I use it offline?**  
A: No, internet connection required.

**Q: Which jobs/exams are covered?**  
A: All government job PDFs (UPSC, SSC, RRB, State PSCs, Banks, Defense, PSUs)

**Q: Is the eligibility check accurate?**  
A: 97%+ accuracy, but always verify from official notification.

**Q: Can I save multiple profiles?**  
A: Yes, create profiles for different family members.

**Q: How often is the data updated?**  
A: Real-time - as soon as you upload a PDF.

**Q: Is my data safe?**  
A: Yes, encrypted and secure. We follow GDPR-like practices.

**Q: Can I delete my data?**  
A: Yes, contact support or use "Delete Profile" option.

**Q: What if I find incorrect information?**  
A: Report it immediately. We'll review and correct.

**Q: Can I use this for private sector jobs?**  
A: Designed for government jobs, but may work for structured PDFs.

---

**Last Updated:** December 9, 2026  
**Version:** 1.0.0  
**For Support:** support@bharatgov-ai.com

**🇮🇳 Built with ❤️ for Indian Job Seekers**


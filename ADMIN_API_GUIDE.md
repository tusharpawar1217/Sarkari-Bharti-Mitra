# BharatGov AI - Admin API Guide

## 🎯 Managing Job Notifications

Job notifications are now stored in a **database** and can be managed by administrators through REST API endpoints. No code changes needed!

---

## 📋 Prerequisites

1. **Authentication Required**: You must be logged in to use admin endpoints
2. **Get Access Token**: Login first to get your JWT token

```bash
# Login to get access token
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "YourPassword123"
  }'

# Response will contain:
# {
#   "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
#   "refresh_token": "...",
#   "token_type": "bearer"
# }
```

3. **Use Token in Headers**: Include the access token in all admin requests:
```bash
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## 🚀 Admin API Endpoints

### Base URL
```
http://localhost:8000/api/v1/admin
```

---

## 1️⃣ **Create New Job Notification**

**POST** `/api/v1/admin/notifications`

```bash
curl -X POST "http://localhost:8000/api/v1/admin/notifications" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "notification_id": "notif_ssc_je_2027",
    "title": "SSC Junior Engineer (Civil / Electrical / Mechanical) 2027",
    "organization": "Staff Selection Commission (SSC)",
    "advt_no": "SSC-JE-2027",
    "board_type": "latest_jobs",
    "sector": "Central Clerical & Inspector",
    "state": "All India",
    "qualification_level": "diploma",
    "qualification_label": "Diploma / B.E. / B.Tech in Engineering",
    "vacancies": 1850,
    "vacancy_breakdown": {
      "UR": 785,
      "OBC": 490,
      "SC": 280,
      "ST": 140,
      "EWS": 155
    },
    "min_age": 18,
    "max_age": 30,
    "fee": {
      "general_obc_ews": 100,
      "sc_st_female": 0
    },
    "pay_scale": "Pay Level 6 (₹35,400 - ₹1,12,400)",
    "start_date": "2027-01-15",
    "last_date": "2027-02-15",
    "exam_date": "2027-04-10",
    "selection_stages": [
      "Paper-I (CBT)",
      "Paper-II (Descriptive)"
    ],
    "highlights": [
      "Diploma or B.Tech holders eligible",
      "Central government job with good pay scale",
      "No age relaxation for PwBD candidates"
    ],
    "official_url": "https://ssc.gov.in",
    "is_new": true,
    "is_expired": false,
    "physical_required": false
  }'
```

**Response:**
```json
{
  "id": 15,
  "notification_id": "notif_ssc_je_2027",
  "title": "SSC Junior Engineer (Civil / Electrical / Mechanical) 2027",
  "organization": "Staff Selection Commission (SSC)",
  "board_type": "latest_jobs",
  "sector": "Central Clerical & Inspector",
  "state": "All India",
  "vacancies": 1850,
  "start_date": "2027-01-15",
  "last_date": "2027-02-15",
  "is_new": true,
  "is_expired": false,
  "created_at": "2026-12-17T16:00:00",
  "updated_at": null
}
```

---

## 2️⃣ **List All Job Notifications**

**GET** `/api/v1/admin/notifications`

**Query Parameters:**
- `skip` (default: 0) - Pagination offset
- `limit` (default: 50, max: 100) - Number of results
- `organization` (optional) - Filter by organization name
- `board_type` (optional) - Filter by type (latest_jobs, admit_card, result, answer_key, upcoming)
- `is_expired` (optional) - Filter by expiration status (true/false)

```bash
# Get all notifications
curl "http://localhost:8000/api/v1/admin/notifications"

# Get active jobs only
curl "http://localhost:8000/api/v1/admin/notifications?is_expired=false&board_type=latest_jobs"

# Get SSC notifications
curl "http://localhost:8000/api/v1/admin/notifications?organization=SSC"

# Pagination
curl "http://localhost:8000/api/v1/admin/notifications?skip=0&limit=20"
```

---

## 3️⃣ **Get Single Notification**

**GET** `/api/v1/admin/notifications/{notification_id}`

```bash
curl "http://localhost:8000/api/v1/admin/notifications/notif_ssc_je_2027"
```

---

## 4️⃣ **Update Job Notification**

**PATCH** `/api/v1/admin/notifications/{notification_id}`

```bash
curl -X PATCH "http://localhost:8000/api/v1/admin/notifications/notif_ssc_je_2027" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "vacancies": 2000,
    "last_date": "2027-02-20",
    "highlights": [
      "Diploma or B.Tech holders eligible",
      "Central government job with good pay scale",
      "Extended deadline to Feb 20"
    ]
  }'
```

**Note:** Only provide fields you want to update. Other fields remain unchanged.

---

## 5️⃣ **Mark Notification as Expired**

**POST** `/api/v1/admin/notifications/{notification_id}/mark-expired`

```bash
curl -X POST "http://localhost:8000/api/v1/admin/notifications/notif_ssc_je_2027/mark-expired" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response:**
```json
{
  "message": "Notification 'notif_ssc_je_2027' marked as expired",
  "notification": {
    "id": 15,
    "notification_id": "notif_ssc_je_2027",
    "is_expired": true,
    ...
  }
}
```

---

## 6️⃣ **Delete Job Notification**

**DELETE** `/api/v1/admin/notifications/{notification_id}`

```bash
curl -X DELETE "http://localhost:8000/api/v1/admin/notifications/notif_ssc_je_2027" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response:**
```json
{
  "message": "Job notification 'notif_ssc_je_2027' deleted successfully"
}
```

---

## 7️⃣ **Bulk Import Notifications**

**POST** `/api/v1/admin/notifications/bulk-import`

```bash
curl -X POST "http://localhost:8000/api/v1/admin/notifications/bulk-import" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '[
    {
      "notification_id": "notif_upsc_cse_2027",
      "title": "UPSC Civil Services (IAS / IPS / IFS) 2027",
      "organization": "Union Public Service Commission (UPSC)",
      "advt_no": "CSE-2027",
      "board_type": "latest_jobs",
      "sector": "Civil Services",
      "state": "All India",
      "qualification_level": "bachelors",
      "qualification_label": "Any Bachelor'\''s Degree",
      "vacancies": 1050,
      "vacancy_breakdown": {"UR": 420, "OBC": 285, "SC": 158, "ST": 82, "EWS": 105},
      "min_age": 21,
      "max_age": 32,
      "fee": {"general_obc_ews": 100, "sc_st_female": 0},
      "pay_scale": "Pay Level 10 (₹56,100 - ₹1,77,500)",
      "start_date": "2027-02-01",
      "last_date": "2027-03-01",
      "exam_date": "2027-06-05",
      "selection_stages": ["Prelims (GS + CSAT)", "Mains (9 Papers)", "Personality Test"],
      "highlights": ["Most prestigious civil services exam", "6 attempts for general category"],
      "official_url": "https://www.upsc.gov.in",
      "is_new": true,
      "is_expired": false,
      "physical_required": false
    },
    {
      "notification_id": "notif_rrb_ntpc_2027",
      "title": "RRB NTPC Graduate Level 2027",
      ...
    }
  ]'
```

**Response:**
```json
{
  "message": "Bulk import completed",
  "imported": 2,
  "skipped": 0,
  "total": 2
}
```

---

## 📊 Field Reference

### Required Fields
| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `notification_id` | string | Unique ID | `"notif_ssc_cgl_2027"` |
| `title` | string | Job title | `"SSC CGL 2027"` |
| `organization` | string | Recruiting body | `"Staff Selection Commission"` |
| `advt_no` | string | Advertisement number | `"SSC-CGL-2027"` |
| `board_type` | string | Type of notification | `"latest_jobs"` |
| `sector` | string | Job sector | `"Central Clerical & Inspector"` |
| `state` | string | State or region | `"All India"` or `"Maharashtra"` |
| `qualification_level` | string | Education level | `"high_school"`, `"intermediate"`, `"bachelors"`, `"diploma"` |
| `qualification_label` | string | Human-readable qualification | `"12th Pass (HSC)"` |
| `vacancy_breakdown` | object | Category-wise vacancies | `{"UR": 100, "OBC": 50, ...}` |
| `min_age` | integer | Minimum age | `18` |
| `max_age` | integer | Maximum age | `30` |
| `fee` | object | Application fee | `{"general_obc_ews": 100, "sc_st_female": 0}` |
| `pay_scale` | string | Salary range | `"Pay Level 4 (₹25,500 - ₹63,200)"` |
| `start_date` | string (ISO date) | Application start date | `"2027-01-15"` |
| `last_date` | string (ISO date) | Application deadline | `"2027-02-15"` |
| `selection_stages` | array | Selection process | `["Prelims", "Mains", "Interview"]` |
| `highlights` | array | Key points | `["10th pass eligible", "Age relaxation available"]` |
| `official_url` | string | Official website | `"https://ssc.gov.in"` |

### Optional Fields
| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `vacancies` | integer | Total vacancies | `null` |
| `exam_date` | string (ISO date) | Exam date | `null` |
| `is_new` | boolean | Show NEW badge | `false` |
| `is_expired` | boolean | Mark as expired | `false` |
| `physical_required` | boolean | Physical test required | `false` |

### Board Types
- `latest_jobs` - Active job recruitment
- `admit_card` - Exam admit cards
- `result` - Result announcements
- `answer_key` - Answer key releases
- `upcoming` - Upcoming notifications

---

## 🔐 Security Notes

1. **Authentication Required**: All admin endpoints require valid JWT token
2. **TODO: Add Role-Based Access Control**: Currently any authenticated user can use admin endpoints
3. **Future Enhancement**: Add `is_admin` flag to User model

---

## 🎨 Integration with Frontend

The frontend automatically fetches notifications from the database:

```
GET /api/v1/jobs/notifications
```

No code changes needed - just add/update notifications via admin API!

---

## 📝 Example Workflow

### Adding a New Job Notification

1. **Login as Admin**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"email": "admin@example.com", "password": "Admin123"}'
   ```

2. **Copy Access Token** from response

3. **Create Notification**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/admin/notifications" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d @new_notification.json
   ```

4. **Verify on Frontend**: Open http://localhost:3000 → Job Notifications

5. **Update if Needed**
   ```bash
   curl -X PATCH "http://localhost:8000/api/v1/admin/notifications/notif_id" \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"last_date": "2027-03-01"}'
   ```

6. **Mark Expired After Deadline**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/admin/notifications/notif_id/mark-expired" \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```

---

## 🔍 Testing with Postman

1. **Import Collection**: Create new Postman collection "BharatGov Admin API"
2. **Set Base URL**: `http://localhost:8000/api/v1/admin`
3. **Add Authorization**: Bearer Token (paste your access_token)
4. **Create Requests**: 
   - POST Create Notification
   - GET List Notifications
   - PATCH Update Notification
   - DELETE Delete Notification

---

## ✅ Benefits

✅ **No Code Changes** - Add jobs without touching code  
✅ **Audit Trail** - Track who created/updated each notification  
✅ **Easy Bulk Import** - Import from JSON/Excel  
✅ **Search & Filter** - Find notifications quickly  
✅ **Version Control** - Database backup = notification history  
✅ **API First** - Integrate with scraping tools, webhooks  
✅ **Role-Based Access** - Control who can add/edit jobs (TODO)  

---

## 🚀 Next Steps

1. ✅ Database model created
2. ✅ Admin API endpoints implemented
3. ⏳ Migrate hardcoded notifications to database
4. ⏳ Build simple admin UI (React dashboard)
5. ⏳ Add role-based access control
6. ⏳ Integrate web scraping for auto-import
7. ⏳ Add email notifications on new jobs
8. ⏳ Add calendar sync for deadlines

---

**Happy Managing! 🎉**

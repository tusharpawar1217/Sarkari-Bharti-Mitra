# BharatGov AI - Deployment Guide

**Version:** 1.0.0  
**Last Updated:** December 9, 2026

---

## Table of Contents

1. [Deployment Overview](#deployment-overview)
2. [Prerequisites](#prerequisites)
3. [Backend Deployment (Render.com)](#backend-deployment-rendercom)
4. [Frontend Deployment (Vercel)](#frontend-deployment-vercel)
5. [Database Setup (Supabase)](#database-setup-supabase)
6. [Environment Configuration](#environment-configuration)
7. [CI/CD Pipeline](#cicd-pipeline)
8. [Domain & SSL](#domain--ssl)
9. [Monitoring & Logging](#monitoring--logging)
10. [Troubleshooting](#troubleshooting)

---

## Deployment Overview

### Production Architecture

```
Users
  │
  ├─► Frontend (Vercel)      ─► https://bharatgov-ai.vercel.app
  │                              ├─► CDN (Global)
  │                              └─► Automatic HTTPS
  │
  ├─► Backend (Render.com)    ─► https://api.bharatgov-ai.onrender.com
  │                              ├─► Auto-scaling
  │                              └─► Health checks
  │
  └─► Database (Supabase)     ─► Managed PostgreSQL
                                 ├─► Connection pooling
                                 └─► Automatic backups
```

### Deployment Steps Summary

1. **Database:** Setup Supabase PostgreSQL
2. **Backend:** Deploy to Render.com
3. **Frontend:** Deploy to Vercel
4. **CI/CD:** Configure GitHub Actions
5. **Domain:** Configure custom domain
6. **Monitoring:** Setup health checks

**Estimated Time:** 30-45 minutes

---

## Prerequisites

### Required Accounts

✅ **GitHub Account** - For code repository  
✅ **Render.com Account** - For backend hosting (free tier available)  
✅ **Vercel Account** - For frontend hosting (free tier available)  
✅ **Supabase Account** - For database (free tier available)  
✅ **Groq Account** - For LLM API (free tier available)

### Required Tools

```bash
# Install Git
git --version

# Install Node.js (v18+)
node --version
npm --version

# Install Python (3.10+)
python --version
pip --version
```

### API Keys

Get API keys from:
- **Groq:** https://console.groq.com/keys
- **OpenAI (optional):** https://platform.openai.com/api-keys
- **Anthropic (optional):** https://console.anthropic.com

---

## Backend Deployment (Render.com)

### Step 1: Create New Web Service

1. Go to https://render.com
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repository
4. Select `bharatgov-ai` repository

### Step 2: Configure Service

**Basic Settings:**
```
Name: bharatgov-ai-backend
Region: Oregon (or closest to users)
Branch: main
Root Directory: backend
```

**Build Settings:**
```
Runtime: Python 3.10
Build Command: pip install -r requirements.txt
Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

**Instance Type:**
```
Free Tier: 512 MB RAM (for testing)
Starter: 2 GB RAM (recommended for production)
```

### Step 3: Environment Variables

Add these environment variables in Render dashboard:

```bash
# LLM API (Required)
GROQ_API_KEY=gsk_...

# Database (Required)
DATABASE_URL=postgresql://postgres:password@db.xxx.supabase.co:5432/postgres

# Server Configuration
API_HOST=0.0.0.0
API_PORT=$PORT
LOG_LEVEL=INFO

# CORS (Add Vercel URL after frontend deployment)
CORS_ORIGINS=https://bharatgov-ai.vercel.app

# File Upload
MAX_UPLOAD_SIZE_MB=10

# OCR
TESSERACT_LANGS=eng+hin+mar
```

### Step 4: Deploy

1. Click **"Create Web Service"**
2. Wait for build to complete (3-5 minutes)
3. Check logs for errors
4. Test health endpoint:

```bash
curl https://bharatgov-ai-backend.onrender.com/api/v1/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "database_connected": true,
  "llm_provider": "groq"
}
```

### Step 5: Custom Domain (Optional)

1. Go to **Settings** → **Custom Domain**
2. Add your domain: `api.bharatgov-ai.com`
3. Configure DNS:

```
Type: CNAME
Name: api
Value: bharatgov-ai-backend.onrender.com
```

4. Wait for SSL certificate (automatic, ~10 minutes)

### Render.com Tips

**Free Tier Limitations:**
- Sleeps after 15 minutes of inactivity
- Wakes up on first request (~30 seconds)
- 750 hours/month free

**Workaround for Sleep:**
```bash
# Ping service every 10 minutes (cron job or UptimeRobot)
curl https://bharatgov-ai-backend.onrender.com/api/v1/health
```

**Upgrade to Paid:**
- Starter plan: $7/month
- Always on (no sleep)
- More resources

---

## Frontend Deployment (Vercel)

### Step 1: Import Project

1. Go to https://vercel.com
2. Click **"Add New"** → **"Project"**
3. Import from GitHub
4. Select `bharatgov-ai` repository

### Step 2: Configure Project

**Framework Preset:**
```
Framework: Vite
Build Command: npm run build
Output Directory: dist
Install Command: npm install
Root Directory: frontend
```

**Environment Variables:**

```bash
# Backend API URL (use Render.com URL)
VITE_API_URL=https://bharatgov-ai-backend.onrender.com

# Features
VITE_ENABLE_ANALYTICS=true
VITE_DEFAULT_LANGUAGE=en
```

### Step 3: Deploy

1. Click **"Deploy"**
2. Wait for build (2-3 minutes)
3. Visit deployment URL:

```
https://bharatgov-ai.vercel.app
```

### Step 4: Custom Domain (Optional)

1. Go to **Settings** → **Domains**
2. Add domain: `bharatgov-ai.com`
3. Configure DNS:

```
Type: A
Name: @
Value: 76.76.21.21

Type: CNAME
Name: www
Value: cname.vercel-dns.com
```

4. SSL certificate: Automatic

### Vercel Tips

**Free Tier:**
- Unlimited deployments
- Automatic HTTPS
- Global CDN
- Preview deployments

**Preview Deployments:**
- Every PR gets unique URL
- Perfect for testing before merge

**Analytics:**
```bash
# Enable Vercel Analytics
npm install @vercel/analytics
```

```typescript
// src/main.tsx
import { Analytics } from '@vercel/analytics/react';

<Analytics />
```

---

## Database Setup (Supabase)

### Step 1: Create Project

1. Go to https://supabase.com
2. Click **"New Project"**
3. Configure:

```
Name: bharatgov-ai
Database Password: [Strong password]
Region: US West (or closest)
Plan: Free Tier
```

4. Wait for project creation (2-3 minutes)

### Step 2: Get Connection String

1. Go to **Settings** → **Database**
2. Find **Connection string** section
3. Copy **URI** format:

```
postgresql://postgres:[YOUR-PASSWORD]@db.xxx.supabase.co:5432/postgres
```

### Step 3: Run Migrations

**Local Setup:**
```bash
cd bharatgov-ai/backend

# Create .env file
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.xxx.supabase.co:5432/postgres

# Run migrations
alembic upgrade head
```

**Expected Output:**
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade -> 001, Initial schema
```

### Step 4: Verify Tables

1. Go to **Table Editor** in Supabase dashboard
2. Verify tables created:
   - ✅ documents
   - ✅ extractions
   - ✅ document_chunks
   - ✅ queries
   - ✅ eligibility_checks
   - ✅ feedback

### Supabase Tips

**Connection Pooling:**
```
Use this for production:
postgresql://postgres:[PASSWORD]@db.xxx.supabase.co:6543/postgres?pgbouncer=true
```

**Automatic Backups:**
- Daily backups (free tier: 7 days retention)
- Weekly backups (paid tier: 30 days)

**Row Level Security:**
```sql
-- Enable RLS for security
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;

-- Create policy
CREATE POLICY "Users can view own documents"
ON documents
FOR SELECT
USING (auth.uid() = user_id);
```

---

## Environment Configuration

### Backend (.env)

Create `.env` file in `backend/`:

```bash
# ======================
# PRODUCTION ENVIRONMENT
# ======================

# LLM API Keys
GROQ_API_KEY=gsk_...
OPENAI_API_KEY=sk-...              # Optional fallback
ANTHROPIC_API_KEY=sk-ant-...       # Optional fallback

# Database
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.xxx.supabase.co:5432/postgres

# Server
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
DEBUG=false

# CORS
CORS_ORIGINS=https://bharatgov-ai.vercel.app,https://www.bharatgov-ai.com

# File Upload
MAX_UPLOAD_SIZE_MB=10
ALLOWED_FILE_TYPES=pdf
UPLOAD_DIR=/tmp/uploads

# OCR
TESSERACT_LANGS=eng+hin+mar
TESSERACT_PATH=/usr/bin/tesseract

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW_SECONDS=60

# Optional: Monitoring
SENTRY_DSN=https://...@sentry.io/...

# Optional: Email (for notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=app-specific-password
```

### Frontend (.env)

Create `.env` file in `frontend/`:

```bash
# Production Backend URL
VITE_API_URL=https://api.bharatgov-ai.com

# Features
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_ELIGIBILITY=true

# Language
VITE_DEFAULT_LANGUAGE=en

# Optional: Analytics
VITE_GA_ID=G-XXXXXXXXXX
```

---

## CI/CD Pipeline

### GitHub Actions Workflow

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      
      - name: Run tests
        run: |
          cd backend
          python test_setup.py
          python test_pdf_processing.py
          python test_extraction.py
  
  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install dependencies
        run: |
          cd frontend
          npm install
      
      - name: Build
        run: |
          cd frontend
          npm run build
      
      - name: Lint
        run: |
          cd frontend
          npm run lint
  
  deploy-backend:
    needs: [test-backend]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Trigger Render Deploy
        run: |
          curl -X POST https://api.render.com/deploy/${{ secrets.RENDER_DEPLOY_HOOK }}
  
  deploy-frontend:
    needs: [test-frontend]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Trigger Vercel Deploy
        run: |
          # Vercel auto-deploys on push to main
          echo "Vercel will auto-deploy"
```

### Setup Secrets

1. Go to GitHub repository → **Settings** → **Secrets and variables** → **Actions**
2. Add secrets:

```
RENDER_DEPLOY_HOOK=https://api.render.com/deploy/srv-...
GROQ_API_KEY=gsk_...
DATABASE_URL=postgresql://...
```

---

## Domain & SSL

### Configure DNS

**For Cloudflare:**

```
Type: A
Name: @
Content: [Vercel IP]
Proxy status: Proxied

Type: CNAME
Name: www
Content: cname.vercel-dns.com
Proxy status: Proxied

Type: CNAME
Name: api
Content: bharatgov-ai-backend.onrender.com
Proxy status: Proxied
```

### SSL Certificates

**Vercel:** Automatic (Let's Encrypt)  
**Render:** Automatic (Let's Encrypt)  
**Cloudflare:** Free Universal SSL

**Verify SSL:**
```bash
curl -I https://bharatgov-ai.com
# Look for: HTTP/2 200
```

---

## Monitoring & Logging

### Health Checks

**Setup UptimeRobot:**
1. Go to https://uptimerobot.com
2. Add monitors:

```
Name: BharatGov AI Frontend
URL: https://bharatgov-ai.com
Interval: 5 minutes

Name: BharatGov AI Backend
URL: https://api.bharatgov-ai.com/api/v1/health
Interval: 5 minutes
```

### Error Tracking (Sentry)

```python
# backend/app/main.py
import sentry_sdk

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    traces_sample_rate=1.0
)
```

### Logging

**Render.com Logs:**
```bash
# View logs in Render dashboard
# Or use Render CLI
render logs -s bharatgov-ai-backend
```

**Vercel Logs:**
```bash
# View in Vercel dashboard
# Or use Vercel CLI
vercel logs bharatgov-ai
```

---

## Troubleshooting

### Backend Issues

**Problem:** Backend returns 503

**Solution:**
1. Check Render logs
2. Verify DATABASE_URL
3. Check LLM API key
4. Restart service

---

**Problem:** CORS errors

**Solution:**
```python
# Update CORS_ORIGINS in .env
CORS_ORIGINS=https://bharatgov-ai.vercel.app,https://bharatgov-ai.com
```

---

### Frontend Issues

**Problem:** API calls failing

**Solution:**
1. Verify VITE_API_URL
2. Check browser console
3. Test API directly:

```bash
curl https://api.bharatgov-ai.com/api/v1/health
```

---

**Problem:** Build fails on Vercel

**Solution:**
```bash
# Check build logs
# Common issues:
# - Missing .env variables
# - TypeScript errors
# - Import errors

# Fix and redeploy
```

---

### Database Issues

**Problem:** Connection timeout

**Solution:**
1. Check Supabase status
2. Verify DATABASE_URL
3. Check connection pooling
4. Use pooler URL (port 6543)

---

## Post-Deployment Checklist

✅ Backend health check passing  
✅ Frontend loads correctly  
✅ Database migrations complete  
✅ File upload working  
✅ PDF extraction working  
✅ Chat/Q&A functional  
✅ Eligibility check working  
✅ Multilingual support active  
✅ SSL certificates valid  
✅ Custom domain configured  
✅ Monitoring setup  
✅ Error tracking enabled  
✅ Backups configured  
✅ CI/CD pipeline active  

---

## Scaling Considerations

**When to scale:**
- Response time >3s
- CPU usage >80%
- RAM usage >90%
- Error rate >5%

**Scaling options:**

**Render.com:**
- Upgrade to Starter plan ($7/mo)
- Upgrade to Professional plan ($25/mo)
- Add horizontal scaling

**Vercel:**
- Pro plan ($20/mo) for more resources
- Enterprise for custom needs

**Supabase:**
- Pro plan ($25/mo) for more connections
- Database size scales automatically

---

**Version:** 1.0.0  
**Last Updated:** December 9, 2026  
**For Support:** deploy@bharatgov-ai.com


# BharatGov AI - Administrator Guide

**For System Administrators & Recruiters**  
**Version:** 1.0.0  
**Last Updated:** December 9, 2026

---

## Table of Contents

1. [Overview](#overview)
2. [System Requirements](#system-requirements)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Database Management](#database-management)
6. [User Management](#user-management)
7. [Monitoring](#monitoring)
8. [Maintenance](#maintenance)
9. [Security](#security)
10. [Troubleshooting](#troubleshooting)

---

## Overview

### System Architecture

```
┌────────────────────────────────────────────────────┐
│                   Load Balancer                     │
└────────────────────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   React      │ │   FastAPI    │ │  PostgreSQL  │
│  Frontend    │ │   Backend    │ │   Database   │
│ (Vercel)     │ │ (Render.com) │ │  (Supabase)  │
└──────────────┘ └──────────────┘ └──────────────┘
        │               │               │
        │               ▼               │
        │       ┌──────────────┐       │
        │       │  LLM APIs    │       │
        │       │ Groq/OpenAI  │       │
        │       └──────────────┘       │
        │                               │
        └───────────────┬───────────────┘
                        ▼
                ┌──────────────┐
                │  FAISS       │
                │  Vector DB   │
                └──────────────┘
```

### Components

**Frontend (Port 3000):**
- React 18 + TypeScript
- Vite development server
- Tailwind CSS styling
- i18next localization

**Backend (Port 8000):**
- FastAPI application
- Uvicorn ASGI server
- Background task processing
- API versioning (v1)

**Database:**
- PostgreSQL 14+
- Async connections (asyncpg)
- 6 main tables
- Alembic migrations

**AI/ML:**
- LLM: Groq (default), OpenAI, Anthropic
- Embeddings: sentence-transformers
- Vector DB: FAISS
- OCR: Tesseract

---

## System Requirements

### Minimum Requirements

**Server:**
- CPU: 2 cores
- RAM: 4 GB
- Storage: 20 GB
- OS: Ubuntu 20.04+ / Windows Server 2019+

**Database:**
- PostgreSQL 14+
- 2 GB RAM
- 10 GB storage

**Network:**
- 10 Mbps upload/download
- HTTPS support
- Domain name (recommended)

### Recommended Requirements

**Server:**
- CPU: 4+ cores
- RAM: 8+ GB
- Storage: 50+ GB SSD
- OS: Ubuntu 22.04 LTS

**Database:**
- PostgreSQL 15+
- 4 GB RAM
- 50 GB SSD
- Backup storage: 100 GB

**Network:**
- 100 Mbps
- CDN (Cloudflare/AWS CloudFront)
- Load balancer

---

## Installation

### Quick Setup (Local Development)

```bash
# 1. Clone repository
git clone https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra.git
cd bharatgov-ai

# 2. Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Configure environment
cp ../.env.example .env
# Edit .env with your settings

# 4. Database setup
alembic upgrade head

# 5. Start backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 6. Frontend setup (new terminal)
cd frontend
npm install
npm run dev
```

### Production Setup (Docker)

```bash
# 1. Clone repository
git clone https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra.git
cd bharatgov-ai

# 2. Configure environment
cp .env.example .env
# Edit .env with production values

# 3. Build and start
docker-compose up -d

# 4. Check status
docker-compose ps

# 5. View logs
docker-compose logs -f
```

### Production Setup (Manual)

#### Backend (Render.com)

```bash
# 1. Create new Web Service
# 2. Connect GitHub repository
# 3. Configure:
Build Command: pip install -r requirements.txt
Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT

# 4. Environment variables (see Configuration section)
# 5. Deploy
```

#### Frontend (Vercel)

```bash
# 1. Import project from GitHub
# 2. Configure:
Framework Preset: Vite
Build Command: npm run build
Output Directory: dist

# 3. Environment variables:
VITE_API_URL=https://your-backend.render.com

# 4. Deploy
```

#### Database (Supabase)

```bash
# 1. Create new project at supabase.com
# 2. Get connection string
# 3. Update DATABASE_URL in backend .env
# 4. Run migrations:
alembic upgrade head
```

---

## Configuration

### Environment Variables

#### Essential Variables

```bash
# .env file

# API Keys (Required)
GROQ_API_KEY=gsk_...                    # Free tier: https://console.groq.com
OPENAI_API_KEY=sk-...                   # Optional alternative
ANTHROPIC_API_KEY=sk-ant-...            # Optional alternative

# Database (Required for persistence)
DATABASE_URL=postgresql://user:pass@host:5432/bharatgov_ai

# Or Supabase
DATABASE_URL=postgresql://postgres:pass@db.xxx.supabase.co:5432/postgres

# Server Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=false                        # Set true for development
LOG_LEVEL=INFO                          # DEBUG/INFO/WARNING/ERROR

# CORS (Frontend URL)
CORS_ORIGINS=http://localhost:3000,https://your-domain.com

# File Upload
MAX_UPLOAD_SIZE_MB=10
ALLOWED_FILE_TYPES=pdf

# OCR Languages
TESSERACT_LANGS=eng+hin+mar
```

#### Optional Variables

```bash
# Redis (Caching - Optional)
REDIS_URL=redis://localhost:6379/0

# Email (Notifications - Optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@bharatgov-ai.com

# Monitoring (Optional)
SENTRY_DSN=https://...@sentry.io/...

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW_SECONDS=60
```

### Frontend Configuration

```bash
# frontend/.env

# API Endpoint
VITE_API_URL=http://localhost:8000      # Development
VITE_API_URL=https://api.your-domain.com  # Production

# Features
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_ELIGIBILITY=true

# Language
VITE_DEFAULT_LANGUAGE=en                # en/hi/mr
```

### Database Configuration

```bash
# alembic.ini

[alembic]
sqlalchemy.url = driver://user:pass@localhost/dbname

# Or use environment variable
# sqlalchemy.url = env:DATABASE_URL
```

---

## Database Management

### Database Schema

**6 Main Tables:**

```sql
documents (
    id SERIAL PRIMARY KEY,
    filename VARCHAR,
    file_path VARCHAR,
    upload_date TIMESTAMP,
    page_count INTEGER,
    detected_language VARCHAR,
    processing_status VARCHAR,
    metadata JSONB
)

extractions (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id) CASCADE,
    organization VARCHAR,
    posts TEXT[],
    vacancies JSONB,
    qualification JSONB,
    age_limit JSONB,
    fees JSONB,
    dates JSONB,
    confidence_score FLOAT,
    created_at TIMESTAMP
)

document_chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id) CASCADE,
    chunk_text TEXT,
    chunk_index INTEGER,
    section_type VARCHAR,
    embedding VECTOR(384),
    metadata JSONB
)

queries (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id),
    query_text TEXT,
    answer_text TEXT,
    citations JSONB,
    confidence FLOAT,
    language VARCHAR,
    created_at TIMESTAMP
)

eligibility_checks (
    id SERIAL PRIMARY KEY,
    candidate_name VARCHAR,
    candidate_data JSONB,
    job_data JSONB,
    result JSONB,
    created_at TIMESTAMP
)

feedback (
    id SERIAL PRIMARY KEY,
    related_id INTEGER,
    feedback_type VARCHAR,
    rating INTEGER,
    comment TEXT,
    created_at TIMESTAMP
)
```

### Migrations

#### Create Migration

```bash
cd backend

# Auto-generate migration
alembic revision --autogenerate -m "description"

# Review migration file in alembic/versions/
# Edit if needed

# Apply migration
alembic upgrade head
```

#### Rollback Migration

```bash
# Rollback one version
alembic downgrade -1

# Rollback to specific version
alembic downgrade <revision_id>

# Rollback all
alembic downgrade base
```

#### Check Migration Status

```bash
# Current version
alembic current

# Migration history
alembic history

# Show SQL for upgrade
alembic upgrade head --sql
```

### Backup & Restore

#### Backup Database

```bash
# Full backup
pg_dump -U username -h host -d bharatgov_ai > backup_$(date +%Y%m%d).sql

# Compressed backup
pg_dump -U username -h host -d bharatgov_ai | gzip > backup_$(date +%Y%m%d).sql.gz

# Backup specific tables
pg_dump -U username -h host -d bharatgov_ai -t documents -t extractions > backup_tables.sql

# Supabase backup
pg_dump -h db.xxx.supabase.co -U postgres -d postgres > backup.sql
```

#### Restore Database

```bash
# Restore from backup
psql -U username -h host -d bharatgov_ai < backup_20261209.sql

# Restore compressed
gunzip -c backup_20261209.sql.gz | psql -U username -h host -d bharatgov_ai

# Restore to Supabase
psql -h db.xxx.supabase.co -U postgres -d postgres < backup.sql
```

#### Automated Backups

```bash
# Cron job (daily at 2 AM)
0 2 * * * /path/to/backup_script.sh

# backup_script.sh
#!/bin/bash
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump -U postgres -h localhost -d bharatgov_ai | gzip > $BACKUP_DIR/backup_$DATE.sql.gz

# Keep only last 7 days
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +7 -delete
```

### Database Optimization

```sql
-- Vacuum and analyze
VACUUM ANALYZE documents;
VACUUM ANALYZE extractions;
VACUUM ANALYZE document_chunks;

-- Reindex
REINDEX TABLE documents;

-- Check table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Check slow queries
SELECT 
    query,
    calls,
    total_time,
    mean_time,
    max_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;
```

---

## User Management

### Admin Creation

```bash
# Create admin user (if implemented)
python manage.py create-admin --email admin@example.com --password SecurePassword123
```

### User Roles (Future Implementation)

- **Admin:** Full system access
- **Recruiter:** Upload PDFs, view analytics
- **User:** Standard access

### User Data Export

```python
# Export user data (GDPR compliance)
from app.core.database import get_db
from app.models.schemas import User

async def export_user_data(user_id: int):
    db = await get_db()
    user = await db.get(User, user_id)
    
    data = {
        "profile": user.dict(),
        "uploads": await db.query(Document).filter_by(user_id=user_id).all(),
        "queries": await db.query(Query).filter_by(user_id=user_id).all(),
        "eligibility_checks": await db.query(EligibilityCheck).filter_by(user_id=user_id).all()
    }
    
    return data
```

---

## Monitoring

### Health Checks

```bash
# API health
curl http://localhost:8000/api/v1/health

# Expected response:
{
    "status": "healthy",
    "version": "1.0.0",
    "database_connected": true,
    "llm_provider": "groq",
    "timestamp": "2026-12-09T10:00:00Z"
}
```

### Logs

```bash
# View backend logs
tail -f backend/logs/app.log

# View with filtering
tail -f backend/logs/app.log | grep ERROR

# Docker logs
docker-compose logs -f backend

# Render.com logs
# View in dashboard: Logs tab
```

### Metrics to Monitor

**System Metrics:**
- CPU usage
- RAM usage
- Disk usage
- Network I/O

**Application Metrics:**
- Request rate (requests/second)
- Response time (p50, p95, p99)
- Error rate (%)
- Active users

**Database Metrics:**
- Connection count
- Query latency
- Table sizes
- Index usage

**LLM API Metrics:**
- API calls/day
- Token usage
- Cost tracking
- Error rate

### Monitoring Tools

**Option 1: Prometheus + Grafana**

```yaml
# docker-compose.yml
prometheus:
  image: prom/prometheus
  volumes:
    - ./prometheus.yml:/etc/prometheus/prometheus.yml
  ports:
    - "9090:9090"

grafana:
  image: grafana/grafana
  ports:
    - "3000:3000"
  environment:
    - GF_SECURITY_ADMIN_PASSWORD=admin
```

**Option 2: Sentry (Error Tracking)**

```python
# backend/app/main.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0
)
```

**Option 3: New Relic / Datadog**

Follow provider-specific integration guides.

---

## Maintenance

### Regular Tasks

**Daily:**
- ✅ Check error logs
- ✅ Monitor API response times
- ✅ Verify LLM API quota

**Weekly:**
- ✅ Review slow queries
- ✅ Check disk usage
- ✅ Update dependencies (security patches)
- ✅ Backup database

**Monthly:**
- ✅ Analyze user metrics
- ✅ Optimize database
- ✅ Review and archive old data
- ✅ Update documentation

### Database Maintenance

```sql
-- Weekly maintenance
VACUUM ANALYZE;
REINDEX DATABASE bharatgov_ai;

-- Archive old documents (>90 days, no activity)
BEGIN;
DELETE FROM documents 
WHERE upload_date < NOW() - INTERVAL '90 days'
  AND id NOT IN (SELECT DISTINCT document_id FROM queries);
COMMIT;

-- Clean up orphaned chunks
DELETE FROM document_chunks 
WHERE document_id NOT IN (SELECT id FROM documents);
```

### Log Rotation

```bash
# /etc/logrotate.d/bharatgov-ai
/var/log/bharatgov-ai/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload bharatgov-ai
    endscript
}
```

---

## Security

### SSL/TLS Certificate

```bash
# Using Let's Encrypt (Certbot)
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Auto-renewal
sudo certbot renew --dry-run

# Cron job for renewal
0 3 * * * certbot renew --quiet
```

### API Key Rotation

```bash
# 1. Generate new API key
# 2. Update .env with new key
# 3. Restart application
docker-compose restart backend

# 4. Verify
curl -H "Authorization: Bearer NEW_KEY" http://localhost:8000/api/v1/health
```

### Security Headers

```python
# backend/app/main.py
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

app.add_middleware(TrustedHostMiddleware, allowed_hosts=["your-domain.com"])
app.add_middleware(HTTPSRedirectMiddleware)  # Redirect HTTP → HTTPS
```

### Rate Limiting

```python
# backend/app/middleware/rate_limit.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.get("/api/v1/endpoint")
@limiter.limit("100/minute")
async def endpoint():
    return {"message": "Limited endpoint"}
```

### Firewall Rules

```bash
# Allow only necessary ports
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# Block direct database access
sudo ufw deny 5432/tcp   # PostgreSQL
```

---

## Troubleshooting

### Common Issues

#### Issue: Backend won't start

**Symptoms:**
```
Error: ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```bash
# Activate virtual environment
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
pip list | grep fastapi
```

---

#### Issue: Database connection failed

**Symptoms:**
```
asyncpg.exceptions.InvalidPasswordError: password authentication failed
```

**Solution:**
```bash
# 1. Verify DATABASE_URL in .env
echo $DATABASE_URL

# 2. Test connection manually
psql -h host -U username -d bharatgov_ai

# 3. Check PostgreSQL is running
sudo systemctl status postgresql

# 4. Reset password if needed
ALTER USER username WITH PASSWORD 'newpassword';
```

---

#### Issue: LLM API key invalid

**Symptoms:**
```
401 Unauthorized: Invalid API key
```

**Solution:**
```bash
# 1. Verify API key
echo $GROQ_API_KEY

# 2. Test API key
curl https://api.groq.com/health -H "Authorization: Bearer $GROQ_API_KEY"

# 3. Get new key from https://console.groq.com
# 4. Update .env and restart
```

---

#### Issue: High memory usage

**Symptoms:**
```
Server slow, RAM usage >90%
```

**Solution:**
```bash
# 1. Check memory usage
free -h

# 2. Identify processes
top -o %MEM

# 3. Restart services
docker-compose restart

# 4. Scale resources (Render.com/Vercel)
# Upgrade to higher plan

# 5. Optimize code (reduce chunk size, limit concurrent requests)
```

---

#### Issue: Slow PDF processing

**Symptoms:**
```
Timeout: Processing takes >30 seconds
```

**Solution:**
```python
# 1. Check PDF size
# Large PDFs (>100 pages) take longer

# 2. Optimize OCR
# In app/core/document_processor/ocr_handler.py
tesseract_config = '--oem 1 --psm 3'  # Faster OCR mode

# 3. Increase timeout
# In app/api/routes/ingestion.py
@app.post("/upload", timeout=300)  # 5 minutes

# 4. Use background tasks
from fastapi import BackgroundTasks
background_tasks.add_task(process_pdf, file)
```

---

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Run with verbose output
uvicorn app.main:app --log-level debug

# Check specific module
import logging
logging.getLogger("app.core.extraction").setLevel(logging.DEBUG)
```

---

## Performance Tuning

### Backend Optimization

```python
# 1. Enable response caching
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

@app.on_event("startup")
async def startup():
    redis = aioredis.from_url("redis://localhost")
    FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache")

# 2. Use connection pooling
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)

# 3. Async endpoints
@app.get("/data")
async def get_data():
    # Use async database calls
    result = await db.execute(query)
    return result
```

### Database Optimization

```sql
-- Add indexes
CREATE INDEX idx_documents_upload_date ON documents(upload_date);
CREATE INDEX idx_extractions_document_id ON extractions(document_id);
CREATE INDEX idx_chunks_document_id ON document_chunks(document_id);

-- Analyze query plans
EXPLAIN ANALYZE SELECT * FROM documents WHERE upload_date > NOW() - INTERVAL '7 days';
```

### Frontend Optimization

```javascript
// 1. Code splitting
const Dashboard = lazy(() => import('./Dashboard'));

// 2. Image optimization
<img src="image.jpg" loading="lazy" />

// 3. Bundle optimization
// vite.config.ts
export default {
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
        }
      }
    }
  }
}
```

---

## Support & Resources

### Official Resources
- **Documentation:** https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra
- **Issues:** https://github.com/tusharpawar1217/Sarkari-Bharti-Mitra/issues
- **Discussions:** GitHub Discussions

### Community
- **Discord:** [Coming Soon]
- **Email:** admin@bharatgov-ai.com

### Professional Support
For enterprise support, contact: support@bharatgov-ai.com

---

**Last Updated:** December 9, 2026  
**Version:** 1.0.0  
**For Technical Support:** admin@bharatgov-ai.com


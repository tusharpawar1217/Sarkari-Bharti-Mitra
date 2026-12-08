# Database Setup Guide - BharatGov AI

## Overview
BharatGov AI supports two database options:
1. **Local PostgreSQL** - For development and self-hosting
2. **Supabase** - Managed PostgreSQL with built-in auth (recommended for production)

## Option 1: Local PostgreSQL Setup

### Step 1: Install PostgreSQL

#### Windows
```powershell
# Using Chocolatey
choco install postgresql

# Or download from https://www.postgresql.org/download/windows/
```

#### macOS
```bash
# Using Homebrew
brew install postgresql@15
brew services start postgresql@15
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Step 2: Create Database

```bash
# Switch to postgres user
sudo -u postgres psql

# Or on Windows
psql -U postgres
```

```sql
-- Create database
CREATE DATABASE bharatgov_ai;

-- Create user with password
CREATE USER bharatgov WITH ENCRYPTED PASSWORD 'your_secure_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE bharatgov_ai TO bharatgov;

-- Connect to database
\c bharatgov_ai

-- Grant schema privileges (PostgreSQL 15+)
GRANT ALL ON SCHEMA public TO bharatgov;

-- Exit
\q
```

### Step 3: Update .env File

Create `.env` file in `backend/` directory:

```env
# Database Configuration
DATABASE_URL=postgresql://bharatgov:your_secure_password@localhost:5432/bharatgov_ai

# Or use connection components
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bharatgov_ai
DB_USER=bharatgov
DB_PASSWORD=your_secure_password
```

### Step 4: Run Migrations

```bash
cd backend

# Run Alembic migrations
alembic upgrade head
```

## Option 2: Supabase Setup (Recommended)

### Step 1: Create Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Click "New Project"
3. Fill in details:
   - **Name**: bharatgov-ai
   - **Database Password**: (use a strong password)
   - **Region**: Choose closest to your users
4. Wait for provisioning (~2 minutes)

### Step 2: Get Connection Details

1. Go to **Settings** → **Database**
2. Under **Connection string**, select **URI** (not Supavisor)
3. Copy the connection string (looks like):
   ```
   postgresql://postgres:[YOUR-PASSWORD]@db.xxxxxxxxxxxxx.supabase.co:5432/postgres
   ```

### Step 3: Update .env File

```env
# Supabase Database
DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.xxxxxxxxxxxxx.supabase.co:5432/postgres

# Supabase Additional (optional)
SUPABASE_URL=https://xxxxxxxxxxxxx.supabase.co
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_role_key
```

### Step 4: Run Migrations

```bash
cd backend

# Install Alembic if not installed
pip install alembic

# Run migrations
alembic upgrade head
```

### Step 5: Verify Setup

Go to **Table Editor** in Supabase dashboard, you should see:
- `documents`
- `extractions`
- `document_chunks`
- `queries`
- `eligibility_checks`
- `feedback`

## Database Schema

### Tables Overview

```
documents                      # PDF documents metadata
├── id (PK)
├── filename
├── source_type
├── file_path
├── page_count
├── detected_language
└── ...

extractions                    # Structured data from documents
├── id (PK)
├── document_id (FK)
├── extraction_data (JSON)
└── confidence_score

document_chunks                # RAG chunks for retrieval
├── id (PK)
├── document_id (FK)
├── content
├── page_number
└── section_name

queries                        # User questions and answers
├── id (PK)
├── document_id (FK)
├── question
├── answer
├── citations (JSON)
└── confidence_score

eligibility_checks             # Eligibility evaluation results
├── id (PK)
├── document_id (FK)
├── candidate_profile (JSON)
├── overall_status
└── criteria_evaluations (JSON)

feedback                       # User feedback
├── id (PK)
├── query_id (FK)
├── rating
└── comment
```

## Verifying Installation

### Check Database Connection

```bash
cd backend
python -c "from app.core.database import engine; import asyncio; asyncio.run(engine.connect())"
```

### Test API with Database

```bash
# Start server
cd backend
python -m uvicorn app.main:app --reload

# Check health endpoint
curl http://localhost:8000/api/v1/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "database_connected": true,
  "vector_db_initialized": false,
  "llm_provider": "groq"
}
```

## Troubleshooting

### Error: "password authentication failed for user bharatgov"

**Solution**:
1. Verify password in `.env` matches the one set during database creation
2. Check PostgreSQL `pg_hba.conf` allows password authentication:
   ```
   # IPv4 local connections:
   host    all             all             127.0.0.1/32            md5
   ```
3. Restart PostgreSQL after changes

### Error: "FATAL: database bharatgov_ai does not exist"

**Solution**:
```sql
-- Create database
sudo -u postgres psql
CREATE DATABASE bharatgov_ai;
```

### Error: "relation 'documents' does not exist"

**Solution**:
```bash
# Run migrations
cd backend
alembic upgrade head
```

### Supabase: Error: "remaining connection slots are reserved"

**Solution**:
1. Reduce `DATABASE_POOL_SIZE` in .env:
   ```env
   DATABASE_POOL_SIZE=5
   DATABASE_MAX_OVERFLOW=10
   ```
2. Or upgrade to Supabase Pro plan for more connections

### Reset Database

```bash
# Drop and recreate (WARNING: deletes all data)
sudo -u postgres psql
DROP DATABASE bharatgov_ai;
CREATE DATABASE bharatgov_ai;
GRANT ALL PRIVILEGES ON DATABASE bharatgov_ai TO bharatgov;

# Or with Alembic
cd backend
alembic downgrade base
alembic upgrade head
```

## Migration Commands

```bash
# Check current version
alembic current

# View migration history
alembic history

# Upgrade to latest
alembic upgrade head

# Downgrade one version
alembic downgrade -1

# Downgrade to base (empty database)
alembic downgrade base

# Create new migration (after model changes)
alembic revision --autogenerate -m "description"
```

## Production Recommendations

### Security
1. Use strong passwords (20+ characters)
2. Enable SSL for database connections
3. Whitelist only necessary IP addresses
4. Use connection pooling with reasonable limits
5. Never commit `.env` file to version control

### Performance
```env
# Optimize connection pool
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=40

# Enable connection pooling with PgBouncer (Supabase Pro)
# Use Supavisor connection string
```

### Backups

#### Supabase
- Automatic daily backups (Pro plan)
- Point-in-time recovery available
- Download backups from dashboard

#### Local PostgreSQL
```bash
# Create backup
pg_dump -U bharatgov bharatgov_ai > backup_$(date +%Y%m%d).sql

# Restore backup
psql -U bharatgov bharatgov_ai < backup_20241208.sql
```

## Next Steps

After database setup:
1. ✅ Database is ready
2. Run test uploads: `/api/v1/ingestion/upload`
3. Test extraction: `/api/v1/extraction/extract/{document_id}`
4. Set `GROQ_API_KEY` in .env for LLM features
5. Continue with Task #7: React Frontend

## Support

- **PostgreSQL Docs**: https://www.postgresql.org/docs/
- **Supabase Docs**: https://supabase.com/docs
- **Alembic Docs**: https://alembic.sqlalchemy.org/

---

**Task #6 Status**: Database setup ready ✅

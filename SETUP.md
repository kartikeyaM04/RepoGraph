# RepoGraph Setup Guide

This guide will help you set up the RepoGraph development environment.

## Quick Start

### 1. Install System Dependencies

**PostgreSQL:**
- macOS: `brew install postgresql@15`
- Ubuntu: `sudo apt-get install postgresql-15`
- Windows: Download from https://www.postgresql.org/download/windows/

**Redis:**
- macOS: `brew install redis`
- Ubuntu: `sudo apt-get install redis-server`
- Windows: Download from https://redis.io/download

**Python 3.10+:**
- Download from https://www.python.org/downloads/

**Node.js 18+:**
- Download from https://nodejs.org/

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env file with your configuration
# Required: DB_NAME, DB_USER, DB_PASSWORD, GEMINI_API_KEY

# Create PostgreSQL database
createdb repograph

# Run migrations
python manage.py migrate

# Verify setup
python manage.py check
```

### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Copy environment file
cp .env.example .env

# Verify setup
npm run build
```

### 4. Start Services

**Terminal 1 - Redis:**
```bash
redis-server
```

**Terminal 2 - Django Backend:**
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python manage.py runserver
```

**Terminal 3 - Celery Worker:**
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
celery -A repograph worker --loglevel=info
```

**Terminal 4 - React Frontend:**
```bash
cd frontend
npm start
```

### 5. Verify Installation

- Backend API: http://localhost:8000/api/
- Django Admin: http://localhost:8000/admin/
- Frontend: http://localhost:3000

## Configuration Details

### Backend Environment Variables (.env)

```env
# Database Configuration
DB_NAME=repograph
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Google Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# Django Settings
SECRET_KEY=your_secret_key_here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# CORS Settings
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### Frontend Environment Variables (.env)

```env
REACT_APP_API_BASE_URL=http://localhost:8000
```

## Installed Dependencies

### Backend (Python)
- Django 5.0+ - Web framework
- django-ninja 1.1+ - REST API framework
- psycopg2-binary 2.9+ - PostgreSQL adapter
- GitPython 3.1+ - Git repository operations
- celery 5.3+ - Background task processing
- redis 5.0+ - Redis client
- google-generativeai 0.3+ - Gemini API client
- pytest 7.4+ - Testing framework
- pytest-django 4.7+ - Django testing integration
- hypothesis 6.92+ - Property-based testing
- django-cors-headers 4.3+ - CORS middleware
- python-dotenv 1.0+ - Environment variable management

### Frontend (Node.js)
- react 18.2+ - UI framework
- react-dom 18.2+ - React DOM renderer
- typescript 5.3+ - Type safety
- reactflow 11.10+ - Graph visualization
- elkjs 0.9+ - Automatic layout
- prismjs 1.29+ - Syntax highlighting
- react-router-dom 6.21+ - Routing
- tailwindcss 3.4+ - CSS framework
- jest 29.7+ - Testing framework
- @testing-library/react 14.1+ - React testing utilities
- fast-check 3.15+ - Property-based testing

## Troubleshooting

### PostgreSQL Connection Issues
- Ensure PostgreSQL is running: `pg_isready`
- Check credentials in .env file
- Verify database exists: `psql -l`

### Redis Connection Issues
- Ensure Redis is running: `redis-cli ping`
- Should return "PONG"

### Port Already in Use
- Backend (8000): Change in `python manage.py runserver 8001`
- Frontend (3000): Change in package.json or use PORT=3001 npm start

### Python Dependencies Installation Fails
- Upgrade pip: `pip install --upgrade pip`
- Install build tools (Ubuntu): `sudo apt-get install python3-dev libpq-dev`

### Node Dependencies Installation Fails
- Clear npm cache: `npm cache clean --force`
- Delete node_modules and package-lock.json, then reinstall

## Next Steps

After successful setup:
1. Review the requirements document: `.kiro/specs/repo-graph/requirements.md`
2. Review the design document: `.kiro/specs/repo-graph/design.md`
3. Start implementing tasks from: `.kiro/specs/repo-graph/tasks.md`

The next task is to implement database models and migrations (Task 2).

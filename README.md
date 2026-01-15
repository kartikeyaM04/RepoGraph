# RepoGraph

AI-powered GitHub repository visualizer that transforms code repositories into interactive 2D graph visualizations.

## Project Structure

```
repograph/
├── backend/          # Django backend
│   ├── core/         # Core Django app
│   ├── repograph/    # Django project settings
│   ├── manage.py
│   └── requirements.txt
├── frontend/         # React frontend
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── tsconfig.json
└── README.md
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

## Backend Setup

1. Create a virtual environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your database credentials and API keys
```

4. Create PostgreSQL database:
```bash
createdb repograph
```

5. Run migrations:
```bash
python manage.py migrate
```

6. Create superuser (optional):
```bash
python manage.py createsuperuser
```

7. Start development server:
```bash
python manage.py runserver
```

8. Start Celery worker (in a separate terminal):
```bash
celery -A repograph worker --loglevel=info
```

9. Start Redis (if not running as a service):
```bash
redis-server
```

## Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Configure environment variables:
```bash
cp .env.example .env
# Edit .env if needed (default points to localhost:8000)
```

3. Start development server:
```bash
npm start
```

The frontend will be available at http://localhost:3000

## Running Tests

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Technology Stack

### Backend
- Django 5.0+ - Web framework
- Django Ninja - REST API framework
- PostgreSQL - Database
- Redis - Caching and task queue
- Celery - Background task processing
- GitPython - Repository cloning
- Google Gemini API - AI analysis
- pytest + Hypothesis - Testing

### Frontend
- React 18+ with TypeScript
- React Flow - Graph visualization
- Tailwind CSS - Styling
- elkjs - Automatic layout
- Prism.js - Syntax highlighting
- Jest + fast-check - Testing

## Development Workflow

1. Backend runs on http://localhost:8000
2. Frontend runs on http://localhost:3000
3. CORS is configured to allow frontend requests
4. API endpoints are available at http://localhost:8000/api/
5. Admin panel at http://localhost:8000/admin/

## Environment Variables

### Backend (.env)
- `DB_NAME` - PostgreSQL database name
- `DB_USER` - PostgreSQL username
- `DB_PASSWORD` - PostgreSQL password
- `DB_HOST` - PostgreSQL host
- `DB_PORT` - PostgreSQL port
- `REDIS_HOST` - Redis host
- `REDIS_PORT` - Redis port
- `GEMINI_API_KEY` - Google Gemini API key
- `SECRET_KEY` - Django secret key
- `DEBUG` - Debug mode (True/False)
- `ALLOWED_HOSTS` - Comma-separated allowed hosts
- `CORS_ALLOWED_ORIGINS` - Comma-separated CORS origins

### Frontend (.env)
- `REACT_APP_API_BASE_URL` - Backend API URL

## License

MIT

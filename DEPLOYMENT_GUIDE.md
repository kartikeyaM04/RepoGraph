# RepoGraph Deployment Guide

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

### Backend Setup

1. **Install dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

2. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your credentials
```

3. **Create database**:
```bash
createdb repograph
```

4. **Run migrations**:
```bash
python manage.py migrate
```

5. **Start services**:
```bash
# Terminal 1: Django
python manage.py runserver

# Terminal 2: Celery
celery -A repograph worker --loglevel=info

# Terminal 3: Redis
redis-server
```

### Frontend Setup

1. **Install dependencies**:
```bash
cd frontend
npm install
```

2. **Configure environment**:
```bash
cp .env.example .env
```

3. **Start development server**:
```bash
npm start
```

## Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api/
- Django Admin: http://localhost:8000/admin/

## Features

✅ GitHub repository cloning and analysis
✅ Interactive 2D graph visualization
✅ AI-powered code insights (Google Gemini)
✅ Real-time progress tracking (SSE)
✅ File dependency exploration
✅ AI chatbot for code questions
✅ Advanced filtering and search
✅ Syntax-highlighted code viewer

## Architecture

- **Backend**: Django + Django Ninja + Celery
- **Frontend**: React + TypeScript + Tailwind CSS
- **Database**: PostgreSQL
- **Cache**: Redis
- **AI**: Google Gemini API
- **Visualization**: React Flow + elkjs

## API Endpoints

- `POST /api/projects` - Create new project
- `GET /api/projects/{id}/status` - Get project status
- `GET /api/projects/{id}/graph` - Get graph data
- `GET /api/files/{id}` - Get file details
- `POST /api/chat` - Chat with AI about file
- `GET /api/projects/{id}/progress` - SSE progress stream

## Environment Variables

### Backend (.env)
```
DB_NAME=repograph
DB_USER=postgres
DB_PASSWORD=your_password
REDIS_HOST=localhost
REDIS_PORT=6379
GEMINI_API_KEY=your_api_key
SECRET_KEY=your_secret_key
```

### Frontend (.env)
```
REACT_APP_API_BASE_URL=http://localhost:8000
```

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running: `pg_isready`
- Check credentials in .env

### Redis Connection Issues
- Ensure Redis is running: `redis-cli ping`

### Celery Not Processing Tasks
- Check Celery worker is running
- Verify Redis connection

### Frontend Not Loading
- Check backend is running on port 8000
- Verify CORS settings in Django

## Production Deployment

For production deployment:
1. Set `DEBUG=False` in Django settings
2. Configure proper SECRET_KEY
3. Set up proper CORS origins
4. Use production-grade web server (gunicorn)
5. Set up SSL/TLS certificates
6. Configure proper database backups
7. Set up monitoring and logging

## Support

For issues or questions, refer to:
- SETUP.md for detailed setup
- README.md for project overview
- IMPLEMENTATION_STATUS.md for feature status

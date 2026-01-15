# RepoGraph Technical Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Backend Documentation](#backend-documentation)
4. [Frontend Documentation](#frontend-documentation)
5. [API Reference](#api-reference)
6. [Data Models](#data-models)
7. [Services](#services)
8. [Deployment](#deployment)
9. [Security](#security)
10. [Performance](#performance)

---

## System Overview

RepoGraph is an AI-powered GitHub repository visualizer that transforms code repositories into interactive 2D graph visualizations. The system analyzes repository structure, detects dependencies, identifies frontend-backend connections, and provides AI-generated insights about code files.

### Key Features
- **Repository Analysis**: Clones and parses GitHub repositories
- **Dependency Detection**: Identifies imports and API calls
- **Bridge Detection**: Connects React frontend to Django backend endpoints
- **AI Analysis**: Uses Google Gemini API for code insights
- **Interactive Visualization**: React Flow-based graph with filtering
- **Real-time Updates**: Server-Sent Events for progress tracking
- **Code Exploration**: Syntax-highlighted code viewer with dependencies

### Technology Stack

**Backend:**
- Django 5.0+ (Web framework)
- Django Ninja (REST API)
- PostgreSQL 15+ (Database)
- Redis 7+ (Caching & task queue)
- Celery (Background tasks)
- GitPython (Repository operations)
- Google Gemini API (AI analysis)

**Frontend:**
- React 18+ with TypeScript
- React Flow (Graph visualization)
- elkjs (Automatic layout)
- Tailwind CSS (Styling)
- Prism.js (Syntax highlighting)
- React Router (Navigation)

---

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      React Frontend                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Graph Canvas │  │   Sidebar    │  │   Chatbot    │      │
│  │ (React Flow) │  │              │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                    REST API (Django Ninja)
                    SSE (Server-Sent Events)
                            │
┌─────────────────────────────────────────────────────────────┐
│                      Django Backend                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │     Repo     │  │     AST      │  │    Bridge    │      │
│  │  Processor   │  │    Parser    │  │    Engine    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  AI Agent    │  │  PostgreSQL  │  │    Redis     │      │
│  │  (Gemini)    │  │   Database   │  │    Cache     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                               │
│  ┌──────────────────────────────────────────────────┐       │
│  │              Celery Worker                        │       │
│  │  - process_repository task                        │       │
│  │  - cleanup_temp_directories task                  │       │
│  └──────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **User submits GitHub URL** → Frontend sends POST to `/api/projects`
2. **Backend creates Project** → Triggers Celery task
3. **Celery clones repository** → Updates status to 'cloning'
4. **AST Parser analyzes files** → Extracts structure and dependencies
5. **Bridge Engine finds connections** → Matches frontend API calls to backend URLs
6. **AI Agent analyzes code** → Generates insights using Gemini API
7. **Frontend polls status** → Receives updates via SSE
8. **Graph data loaded** → Frontend renders interactive visualization

---

## Backend Documentation

### Project Structure

```
backend/
├── core/
│   ├── models.py           # Database models
│   ├── api.py              # API endpoints
│   ├── schemas.py          # Pydantic schemas
│   ├── tasks.py            # Celery tasks
│   ├── admin.py            # Django admin
│   ├── services/
│   │   ├── repo_processor.py    # Repository cloning
│   │   ├── ast_parser.py        # Code parsing
│   │   ├── bridge_engine.py     # Frontend-backend detection
│   │   └── ai_agent.py          # AI analysis
│   ├── migrations/
│   └── tests/
├── repograph/
│   ├── settings.py         # Django settings
│   ├── urls.py             # URL configuration
│   ├── celery.py           # Celery configuration
│   ├── wsgi.py
│   └── asgi.py
├── manage.py
├── requirements.txt
└── pytest.ini
```

### Database Models

#### Project Model
```python
class Project(models.Model):
    github_url = models.URLField(unique=True)
    repo_name = models.CharField(max_length=255)
    repo_owner = models.CharField(max_length=255)
    branch = models.CharField(max_length=255, default='main')
    commit_hash = models.CharField(max_length=40)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
```

**Status Choices:**
- `pending`: Initial state
- `cloning`: Repository being cloned
- `parsing`: Files being parsed
- `analyzing`: AI analysis in progress
- `complete`: Analysis finished
- `failed`: Error occurred

#### FileNode Model
```python
class FileNode(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    file_path = models.CharField(max_length=512)
    file_type = models.CharField(max_length=20, choices=FILE_TYPE_CHOICES)
    content = models.TextField()
    content_hash = models.CharField(max_length=64)  # SHA256
    line_count = models.IntegerField(default=0)
    
    # AI-generated fields
    ai_purpose = models.TextField(null=True, blank=True)
    ai_logic_flow = models.TextField(null=True, blank=True)
    ai_external_calls = models.JSONField(default=list)
    ai_complexity_score = models.IntegerField(null=True, blank=True)
    ai_analyzed_at = models.DateTimeField(null=True, blank=True)
```

**File Type Choices:**
- `frontend`: React/JavaScript files
- `backend`: Python/Django files
- `config`: Configuration files
- `model`: Database models
- `other`: Other files

#### Dependency Model
```python
class Dependency(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    source_file = models.ForeignKey(FileNode, related_name='outward_dependencies')
    target_file = models.ForeignKey(FileNode, related_name='inward_dependencies')
    dependency_type = models.CharField(max_length=20, choices=DEPENDENCY_TYPE_CHOICES)
    line_number = models.IntegerField(null=True, blank=True)
    confidence = models.FloatField(default=1.0)  # 0.0 to 1.0
```

**Dependency Type Choices:**
- `import`: Standard import statement
- `api_call`: API endpoint call
- `bridge`: Frontend-backend connection

### Services

#### RepoProcessor Service

**Purpose:** Handles GitHub repository cloning and metadata extraction.

**Key Methods:**
```python
class RepoProcessor:
    def validate_url(self, github_url: str) -> bool:
        """Validates GitHub URL format and security"""
        
    def clone_repository(self, github_url: str, project_id: int) -> Path:
        """Clones repository to temporary directory"""
        
    def get_repo_metadata(self, repo_path: Path) -> Dict[str, str]:
        """Extracts repo name, owner, branch, commit hash"""
        
    def cleanup_temp_directory(self, repo_path: Path) -> None:
        """Deletes temporary clone directory"""
```

**Security Features:**
- URL validation with regex pattern
- Command injection prevention
- Size limit enforcement (500MB)
- Sanitization of special characters

#### ASTParser Service

**Purpose:** Parses source code files and extracts structure.

**Key Methods:**
```python
class ASTParser:
    def categorize_file(self, file_path: Path) -> str:
        """Determines file type based on extension and path"""
        
    def parse_python(self, content: str) -> ParseResult:
        """Parses Python using ast module"""
        
    def parse_javascript(self, content: str) -> ParseResult:
        """Parses JavaScript/React using regex"""
        
    def parse_file(self, file_path: Path, content: str) -> ParseResult:
        """Orchestrates parsing based on file type"""
```

**ParseResult Structure:**
```python
@dataclass
class ParseResult:
    imports: List[str]
    function_definitions: List[str]
    class_definitions: List[str]
    api_calls: List[APICall]
    line_count: int
```

**Supported Languages:**
- Python (.py) - Uses `ast` module
- JavaScript (.js, .jsx) - Uses regex patterns
- TypeScript (.ts, .tsx) - Uses regex patterns

#### BridgeEngine Service

**Purpose:** Identifies connections between React frontend and Django backend.

**Key Methods:**
```python
class BridgeEngine:
    def extract_django_urls(self, content: str, file_path: str) -> List[URLPattern]:
        """Parses Django urls.py to extract URL patterns"""
        
    def match_url_pattern(self, api_call: str, pattern: URLPattern) -> tuple[bool, float]:
        """Matches API call against Django URL pattern"""
        
    def find_bridges(self, frontend_files: List[Dict], backend_files: List[Dict], 
                     api_calls: List[Dict]) -> List[BridgeConnection]:
        """Matches API calls to backend endpoints"""
```

**Matching Logic:**
- Exact match: confidence = 1.0
- Regex match: confidence = 0.9
- Partial match: confidence = 0.6
- Minimum confidence threshold: 0.6

#### AIAgent Service

**Purpose:** Analyzes code files using Google Gemini API.

**Key Methods:**
```python
class AIAgent:
    def analyze_file(self, file_content: str, file_path: str) -> Optional[FileAnalysis]:
        """Analyzes file with caching"""
        
    def generate_chat_response(self, file_content: str, file_path: str,
                               dependencies: List[Dict], user_message: str,
                               conversation_history: List[Message]) -> str:
        """Generates chatbot response"""
```

**Caching Strategy:**
- Cache key: SHA256 hash of file content
- Cache TTL: 7 days
- Storage: Redis
- Cache hit avoids API call

**Retry Logic:**
- Maximum retries: 3
- Exponential backoff: 1s, 2s, 4s
- Handles rate limits and transient errors

### Celery Tasks

#### process_repository Task

**Purpose:** Background processing of repository analysis.

**Workflow:**
1. Update status to 'cloning'
2. Clone repository using RepoProcessor
3. Extract metadata
4. Update status to 'parsing'
5. Parse all files with ASTParser
6. Create FileNode records
7. Detect dependencies from imports
8. Find bridges with BridgeEngine
9. Update status to 'analyzing'
10. AI analysis with AIAgent
11. Cleanup temporary directory
12. Update status to 'complete'

**Error Handling:**
- Catches all exceptions
- Updates Project.error_message
- Sets status to 'failed'
- Cleans up temporary files

#### cleanup_temp_directories Task

**Purpose:** Scheduled cleanup of orphaned directories.

**Schedule:** Runs every hour

**Logic:**
- Deletes completed/failed project dirs older than 5 minutes
- Deletes orphaned dirs older than 1 hour
- Handles permission errors gracefully

---

## Frontend Documentation

### Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── FileNode.tsx          # Custom React Flow node
│   │   ├── GraphCanvas.tsx       # Main graph component
│   │   ├── GraphFilters.tsx      # Filter controls
│   │   ├── Sidebar.tsx           # File details panel
│   │   ├── Chatbot.tsx           # AI chat interface
│   │   └── ProgressIndicator.tsx # Progress display
│   ├── pages/
│   │   ├── HomePage.tsx          # URL input page
│   │   └── GraphPage.tsx         # Graph visualization page
│   ├── services/
│   │   └── api.ts                # API service layer
│   ├── hooks/
│   │   └── useSSE.ts             # Server-Sent Events hook
│   ├── utils/
│   │   ├── layoutEngine.ts       # elkjs integration
│   │   └── filterNodes.ts        # Node filtering logic
│   ├── types/
│   │   └── index.ts              # TypeScript types
│   ├── App.tsx                   # Main app component
│   ├── index.tsx                 # Entry point
│   └── index.css                 # Global styles
├── package.json
├── tsconfig.json
└── tailwind.config.js
```

### Components

#### GraphCanvas Component

**Purpose:** Main graph visualization using React Flow.

**Props:**
```typescript
interface GraphCanvasProps {
  nodes: Node[];
  edges: Edge[];
  onNodeClick?: (node: Node) => void;
}
```

**Features:**
- Custom FileNode component with color coding
- Automatic layout with elkjs
- Pan, zoom, and drag interactions
- Minimap for navigation
- Re-layout button
- Edge styling based on dependency type

**Node Colors:**
- Blue (#3B82F6): Frontend files
- Green (#10B981): Backend files
- Yellow (#F59E0B): Config files
- Purple (#8B5CF6): Model files
- Gray (#6B7280): Other files

#### Sidebar Component

**Purpose:** Displays detailed file information.

**Props:**
```typescript
interface SidebarProps {
  fileDetails: FileDetails | null;
  onClose: () => void;
  onDependencyClick?: (fileId: number) => void;
}
```

**Features:**
- Slide-in animation from right
- AI-generated purpose summary
- Complexity score visualization
- Inward/outward dependencies
- Syntax-highlighted code snippet (first 50 lines)
- Clickable dependencies for navigation
- Close on Escape key or outside click

#### Chatbot Component

**Purpose:** AI-powered conversational interface.

**Props:**
```typescript
interface ChatbotProps {
  fileId: number;
  fileName: string;
  onClose: () => void;
}
```

**Features:**
- Message history with timestamps
- Auto-scroll to latest message
- Loading indicator
- Conversation context maintained
- Enter to send, Shift+Enter for newline

#### GraphFilters Component

**Purpose:** Filter controls for graph visibility.

**Filters:**
- Hide node_modules
- Hide tests (test/, spec/, __tests__)
- Hide stylesheets (.css, .scss, .less)
- Live search by file name

### Hooks

#### useSSE Hook

**Purpose:** Manages Server-Sent Events connection.

**Usage:**
```typescript
const { data, error, isConnected, disconnect } = useSSE(url);
```

**Features:**
- Automatic connection management
- Reconnection on disconnect (3s delay)
- Parses JSON messages
- Closes on complete/failed status

### Layout Engine

**Purpose:** Automatic graph layout using elkjs.

**Algorithm:** Layered (Sugiyama-based)

**Configuration:**
```typescript
{
  algorithm: 'layered',
  direction: 'DOWN',
  spacing: {
    node: 80,      // Horizontal spacing
    rank: 100      // Vertical spacing
  }
}
```

**Performance:**
- Runs asynchronously
- Shows loading indicator
- Animates node transitions (500ms)

---

## API Reference

### Base URL
```
http://localhost:8000/api
```

### Endpoints

#### 1. Create Project

**Endpoint:** `POST /api/projects`

**Request Body:**
```json
{
  "github_url": "https://github.com/owner/repo"
}
```

**Response:**
```json
{
  "id": 1,
  "github_url": "https://github.com/owner/repo",
  "repo_name": "repo",
  "repo_owner": "owner",
  "status": "pending",
  "created_at": "2024-01-15T10:30:00Z",
  "sse_endpoint": "/api/projects/1/progress"
}
```

**Status Codes:**
- 200: Success
- 400: Invalid URL
- 500: Server error

#### 2. Get Project Status

**Endpoint:** `GET /api/projects/{id}/status`

**Response:**
```json
{
  "id": 1,
  "status": "analyzing",
  "progress": 70,
  "error_message": null
}
```

**Progress Mapping:**
- pending: 0%
- cloning: 20%
- parsing: 40%
- analyzing: 70%
- complete: 100%
- failed: 0%

#### 3. Get Graph Data

**Endpoint:** `GET /api/projects/{id}/graph`

**Response:**
```json
{
  "nodes": [
    {
      "id": 1,
      "file_path": "src/App.tsx",
      "file_type": "frontend",
      "line_count": 150,
      "ai_purpose": "Main application component...",
      "ai_complexity_score": 5
    }
  ],
  "edges": [
    {
      "id": 1,
      "source_id": 1,
      "target_id": 2,
      "dependency_type": "import",
      "confidence": 1.0
    }
  ]
}
```

#### 4. Get File Details

**Endpoint:** `GET /api/files/{id}`

**Response:**
```json
{
  "id": 1,
  "file_path": "src/App.tsx",
  "file_type": "frontend",
  "line_count": 150,
  "ai_purpose": "Main application component...",
  "ai_logic_flow": "Renders the main UI...",
  "ai_external_calls": ["axios", "react-router"],
  "ai_complexity_score": 5,
  "inward_dependencies": [...],
  "outward_dependencies": [...],
  "code_snippet": "import React from 'react';\n..."
}
```

#### 5. Chat with AI

**Endpoint:** `POST /api/chat`

**Request Body:**
```json
{
  "file_id": 1,
  "message": "What does this file do?",
  "conversation_history": [
    {
      "role": "user",
      "content": "Previous question"
    },
    {
      "role": "assistant",
      "content": "Previous answer"
    }
  ]
}
```

**Response:**
```json
{
  "message": "This file is the main application component..."
}
```

#### 6. Progress Stream (SSE)

**Endpoint:** `GET /api/projects/{id}/progress`

**Response:** Server-Sent Events stream

**Event Format:**
```
data: {"status": "cloning", "message": "Status: cloning"}

data: {"status": "parsing", "message": "Status: parsing"}

data: {"status": "complete", "message": "Status: complete"}
```

**Error Format:**
```
data: {"error": "Repository not found"}
```

---

## Data Models

### Database Schema

```sql
-- Projects table
CREATE TABLE core_project (
    id SERIAL PRIMARY KEY,
    github_url VARCHAR(200) UNIQUE NOT NULL,
    repo_name VARCHAR(255) NOT NULL,
    repo_owner VARCHAR(255) NOT NULL,
    branch VARCHAR(255) DEFAULT 'main',
    commit_hash VARCHAR(40) NOT NULL,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    error_message TEXT
);

-- FileNodes table
CREATE TABLE core_filenode (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES core_project(id) ON DELETE CASCADE,
    file_path VARCHAR(512) NOT NULL,
    file_type VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    content_hash VARCHAR(64) NOT NULL,
    line_count INTEGER DEFAULT 0,
    ai_purpose TEXT,
    ai_logic_flow TEXT,
    ai_external_calls JSONB DEFAULT '[]',
    ai_complexity_score INTEGER,
    ai_analyzed_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL,
    UNIQUE(project_id, file_path)
);

-- Dependencies table
CREATE TABLE core_dependency (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES core_project(id) ON DELETE CASCADE,
    source_file_id INTEGER REFERENCES core_filenode(id) ON DELETE CASCADE,
    target_file_id INTEGER REFERENCES core_filenode(id) ON DELETE CASCADE,
    dependency_type VARCHAR(20) NOT NULL,
    line_number INTEGER,
    confidence FLOAT DEFAULT 1.0,
    UNIQUE(source_file_id, target_file_id, dependency_type)
);

-- Indexes
CREATE INDEX idx_filenode_project_type ON core_filenode(project_id, file_type);
CREATE INDEX idx_filenode_hash ON core_filenode(content_hash);
CREATE INDEX idx_dependency_project_type ON core_dependency(project_id, dependency_type);
```

### Redis Cache Structure

**AI Analysis Cache:**
```
Key: ai_analysis:{sha256_hash}
Value: JSON serialized FileAnalysis
TTL: 7 days (604800 seconds)
```

**Graph Layout Cache:**
```
Key: graph_layout:{project_id}:{commit_hash}
Value: JSON serialized layout positions
TTL: 24 hours (86400 seconds)
```

**Processing Lock:**
```
Key: processing_lock:{project_id}
Value: "1"
TTL: 1 hour (3600 seconds)
```

---

## Security

### Input Validation

**GitHub URL Validation:**
- Regex pattern: `^https://github\.com/[\w-]+/[\w.-]+/?$`
- Rejects special characters: `;`, `&`, `|`, `` ` ``, `$`, `(`, `)`, `<`, `>`
- Prevents command injection

**File Size Limits:**
- Repository: 500MB maximum
- Individual files: 1MB maximum for parsing
- Code snippets: First 5000 characters for AI analysis

### Authentication & Authorization

**Current Implementation:**
- No authentication (development mode)
- CORS configured for localhost:3000

**Production Recommendations:**
- Implement JWT authentication
- Add user accounts and project ownership
- Rate limiting per user
- API key for Gemini API

### Data Security

**Sensitive Data:**
- Gemini API key stored in environment variables
- Database credentials in .env file
- Never committed to version control

**Temporary Files:**
- Stored in `/tmp/repograph/{project_id}/`
- Cleaned up after processing
- Scheduled cleanup for orphaned files

### CORS Configuration

```python
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://127.0.0.1:3000'
]
CORS_ALLOW_CREDENTIALS = True
```

---

## Performance

### Optimization Strategies

#### Database Optimization

**Query Optimization:**
```python
# Use select_related for foreign keys
FileNode.objects.filter(project=project).select_related('project')

# Use prefetch_related for reverse foreign keys
Dependency.objects.filter(project=project).prefetch_related(
    'source_file', 'target_file'
)
```

**Indexes:**
- `(project_id, file_type)` on FileNode
- `content_hash` on FileNode
- `(project_id, dependency_type)` on Dependency

#### Caching Strategy

**AI Analysis Caching:**
- Cache key: SHA256 of file content
- Avoids redundant API calls
- 7-day TTL balances freshness and efficiency

**Graph Layout Caching:**
- Cache key: project_id + commit_hash
- Speeds up repeated views
- 24-hour TTL

#### Background Processing

**Celery Configuration:**
- Concurrency: 5 workers
- Task timeout: 30 minutes
- Broker: Redis
- Result backend: Redis

**Task Optimization:**
- Shallow clone (depth=1) for speed
- Skip large files (>1MB)
- Skip binary files
- Skip common directories (node_modules, .git, __pycache__)

#### Frontend Optimization

**React Flow:**
- Built-in virtualization for 1000+ nodes
- Lazy rendering of off-screen nodes
- Optimized edge rendering

**Code Splitting:**
- Route-based splitting
- Lazy loading of components
- Dynamic imports

### Performance Metrics

**Expected Performance:**
- Small repo (<100 files): 30-60 seconds
- Medium repo (100-500 files): 1-3 minutes
- Large repo (500-1000 files): 3-5 minutes

**Bottlenecks:**
- Repository cloning (network speed)
- AI analysis (API rate limits)
- Graph layout calculation (CPU intensive)

---

## Deployment

### Development Environment

**Requirements:**
- Python 3.10+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

**Setup Steps:**
1. Clone repository
2. Install backend dependencies: `pip install -r requirements.txt`
3. Install frontend dependencies: `npm install`
4. Configure environment variables
5. Create database: `createdb repograph`
6. Run migrations: `python manage.py migrate`
7. Start services (Django, Celery, Redis, React)

### Production Deployment

**Backend:**
```bash
# Use gunicorn for production
gunicorn repograph.wsgi:application --bind 0.0.0.0:8000 --workers 4

# Use supervisor for Celery
celery -A repograph worker --loglevel=info --concurrency=5
```

**Frontend:**
```bash
# Build production bundle
npm run build

# Serve with nginx or similar
```

**Environment Variables:**
```bash
DEBUG=False
SECRET_KEY=<strong-random-key>
ALLOWED_HOSTS=yourdomain.com
CORS_ALLOWED_ORIGINS=https://yourdomain.com
DATABASE_URL=postgresql://user:pass@host:5432/dbname
REDIS_URL=redis://host:6379/0
GEMINI_API_KEY=<your-api-key>
```

**Database:**
- Use managed PostgreSQL (AWS RDS, Google Cloud SQL)
- Enable connection pooling
- Regular backups
- Monitoring and alerts

**Redis:**
- Use managed Redis (AWS ElastiCache, Redis Cloud)
- Enable persistence
- Configure maxmemory policy

**Web Server:**
- Nginx for static files and reverse proxy
- SSL/TLS certificates (Let's Encrypt)
- Rate limiting
- DDoS protection

### Monitoring

**Metrics to Track:**
- API response times
- Celery task queue length
- Database query performance
- Redis memory usage
- Error rates
- User activity

**Tools:**
- Sentry for error tracking
- Prometheus + Grafana for metrics
- ELK stack for logging
- Uptime monitoring

---

## Troubleshooting

### Common Issues

**Issue: Repository cloning fails**
- Check GitHub URL format
- Verify network connectivity
- Check repository size (<500MB)
- Verify repository is public or credentials provided

**Issue: AI analysis not working**
- Verify GEMINI_API_KEY is set
- Check API quota and rate limits
- Verify Redis is running for caching
- Check file content is not too large

**Issue: Graph not rendering**
- Check browser console for errors
- Verify API is returning data
- Check CORS configuration
- Verify React Flow dependencies installed

**Issue: Celery tasks not processing**
- Verify Redis is running
- Check Celery worker is started
- Verify CELERY_BROKER_URL is correct
- Check task queue: `celery -A repograph inspect active`

**Issue: Database connection errors**
- Verify PostgreSQL is running
- Check database credentials in .env
- Verify database exists
- Check connection limits

### Debug Mode

**Enable Django Debug:**
```python
DEBUG = True
LOGGING = {
    'version': 1,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'DEBUG',
    },
}
```

**Enable Celery Debug:**
```bash
celery -A repograph worker --loglevel=debug
```

**Frontend Debug:**
```bash
# React DevTools
# Redux DevTools (if using Redux)
# Browser console
```

---

## Contributing

### Code Style

**Backend (Python):**
- Follow PEP 8
- Use type hints
- Docstrings for all public methods
- Maximum line length: 100 characters

**Frontend (TypeScript):**
- Follow Airbnb style guide
- Use TypeScript strict mode
- Functional components with hooks
- Proper prop types

### Testing

**Backend Tests:**
```bash
pytest
pytest --cov=core  # With coverage
```

**Frontend Tests:**
```bash
npm test
npm test -- --coverage
```

### Git Workflow

1. Create feature branch: `git checkout -b feature/name`
2. Make changes and commit
3. Push to remote: `git push origin feature/name`
4. Create pull request
5. Code review
6. Merge to main

---

## License

MIT License - See LICENSE file for details

---

## Support

For issues, questions, or contributions:
- GitHub Issues: [repository-url]/issues
- Documentation: This file
- Email: support@repograph.com

---

**Last Updated:** January 2026
**Version:** 1.0.0

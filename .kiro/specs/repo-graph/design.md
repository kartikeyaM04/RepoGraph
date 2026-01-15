# Design Document: RepoGraph

## Overview

RepoGraph is a full-stack AI-powered GitHub repository visualizer that transforms code repositories into interactive 2D graph visualizations. The system architecture follows a clear separation between frontend (React), backend (Django), and AI services (Google Gemini), with PostgreSQL for persistence and Redis for caching.

The core workflow involves:
1. User submits GitHub URL via React frontend
2. Django backend clones repository using GitPython
3. AST parsers extract code structure and dependencies
4. Bridge engine identifies frontend-backend connections
5. AI agent analyzes files and generates insights
6. React Flow renders interactive graph with real-time updates
7. User explores via sidebar, filters, search, and AI chatbot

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
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Frontend:**
- React 18+ with TypeScript
- React Flow for graph visualization
- Tailwind CSS for styling
- elkjs for automatic layout
- Prism.js for syntax highlighting
- EventSource API for SSE

**Backend:**
- Django 5.0+
- Django Ninja for REST APIs
- GitPython for repository cloning
- Celery for background tasks
- PostgreSQL 15+ for data storage
- Redis for caching and task queue

**AI Services:**
- Google Gemini API (gemini-1.5-pro)
- Structured output with JSON schema

## Components and Interfaces

### Backend Components

#### 1. Repo Processor

**Responsibility:** Clone and manage GitHub repositories

**Interface:**
```python
class RepoProcessor:
    def clone_repository(self, github_url: str, project_id: int) -> Path:
        """
        Clone repository to temporary directory.
        Returns path to cloned repo.
        Raises: InvalidURLError, CloneError
        """
        
    def validate_url(self, github_url: str) -> bool:
        """Validate GitHub URL format and accessibility"""
        
    def get_repo_metadata(self, repo_path: Path) -> dict:
        """Extract repo name, owner, branch, commit hash"""
        
    def cleanup_temp_directory(self, repo_path: Path) -> None:
        """Delete temporary clone directory"""
```

**Implementation Details:**
- Use GitPython's `Repo.clone_from()` for cloning
- Clone to `/tmp/repograph/{project_id}/` directory
- Validate URL with regex: `^https://github\.com/[\w-]+/[\w-]+/?$`
- Extract metadata from `.git/config` and HEAD
- Implement size check before cloning (reject > 500MB)

#### 2. AST Parser Service

**Responsibility:** Extract code structure and dependencies from source files

**Interface:**
```python
class ASTParser:
    def parse_file(self, file_path: Path, file_type: str) -> ParseResult:
        """
        Parse file and extract structure.
        Returns ParseResult with imports, definitions, calls.
        """
        
    def parse_python(self, content: str) -> ParseResult:
        """Parse Python using ast module"""
        
    def parse_javascript(self, content: str) -> ParseResult:
        """Parse JS/React using regex patterns"""
        
    def categorize_file(self, file_path: Path) -> FileType:
        """Determine if file is Frontend/Backend/Config/Other"""

class ParseResult:
    imports: List[str]
    function_definitions: List[str]
    class_definitions: List[str]
    api_calls: List[APICall]
    
class APICall:
    method: str  # GET, POST, etc.
    url: str
    line_number: int
```

**Implementation Details:**
- Python: Use `ast.parse()` and `ast.walk()` to extract nodes
- JavaScript/React: Regex patterns for `import`, `require`, `axios`, `fetch`
- API call patterns: `/api/[\w/-]+`, `axios.get('...')`, `fetch('...')`
- File categorization rules:
  - Frontend: `.jsx`, `.tsx`, `.js` in `src/`, `components/`, `pages/`
  - Backend: `.py` in Django project structure
  - Config: `.json`, `.yaml`, `.toml`, `.env`
  - Other: Everything else

#### 3. Bridge Engine

**Responsibility:** Identify connections between React frontend and Django backend

**Interface:**
```python
class BridgeEngine:
    def find_bridges(
        self, 
        frontend_files: List[FileNode],
        backend_files: List[FileNode]
    ) -> List[BridgeConnection]:
        """
        Match API calls in frontend to Django URL patterns.
        Returns list of connections.
        """
        
    def extract_django_urls(self, urls_file: FileNode) -> List[URLPattern]:
        """Parse Django urls.py to extract URL patterns"""
        
    def match_url_pattern(self, api_call: str, pattern: URLPattern) -> bool:
        """Check if API call matches Django URL pattern"""

class BridgeConnection:
    frontend_file: FileNode
    backend_file: FileNode
    api_endpoint: str
    confidence: float  # 0.0 to 1.0
```

**Implementation Details:**
- Parse Django `urls.py` using regex for `path()` and `re_path()`
- Extract URL patterns and convert to regex
- Match frontend API calls against backend patterns
- Handle both absolute (`/api/users/`) and relative (`users/`) paths
- Assign confidence score based on match quality

#### 4. AI Agent Service

**Responsibility:** Analyze code files using Google Gemini API

**Interface:**
```python
class AIAgent:
    def analyze_file(self, file_content: str, file_path: str) -> FileAnalysis:
        """
        Send file to Gemini API for analysis.
        Returns structured analysis.
        Uses Redis cache for identical content.
        """
        
    def generate_chat_response(
        self,
        file_content: str,
        dependencies: List[Dependency],
        user_message: str,
        conversation_history: List[Message]
    ) -> str:
        """Generate chatbot response about specific file"""

class FileAnalysis:
    purpose: str  # 3-sentence summary
    logic_flow: str  # High-level flow description
    external_calls: List[str]  # APIs, libraries used
    complexity_score: int  # 1-10 scale
```

**Implementation Details:**
- Use Gemini 1.5 Pro with structured output
- JSON schema for FileAnalysis response
- Prompt template:
```
Analyze this {file_type} file from path {file_path}.

Return JSON with:
- purpose: 3-sentence summary of what this file does
- logic_flow: High-level description of the logic flow
- external_calls: List of external APIs, libraries, or services used
- complexity_score: Rate complexity from 1 (simple) to 10 (very complex)

File content:
{file_content}
```
- Cache key: `SHA256(file_content)`
- Cache TTL: 7 days
- Retry logic: 3 attempts with exponential backoff

### Frontend Components

#### 1. Graph Canvas (React Flow)

**Responsibility:** Render interactive node-based graph

**Interface:**
```typescript
interface GraphCanvasProps {
  nodes: Node[];
  edges: Edge[];
  onNodeClick: (node: Node) => void;
  filters: GraphFilters;
}

interface Node {
  id: string;
  type: 'file';
  data: {
    label: string;
    filePath: string;
    fileType: 'frontend' | 'backend' | 'config' | 'model';
    lineCount: number;
  };
  position: { x: number; y: number };
}

interface Edge {
  id: string;
  source: string;
  target: string;
  type: 'dependency' | 'bridge';
  animated: boolean;
}
```

**Implementation Details:**
- Custom node component with color coding:
  - Blue (#3B82F6): React/Frontend files
  - Green (#10B981): Django/Backend files
  - Yellow (#F59E0B): Config files
  - Purple (#8B5CF6): Model files
- Node size scales with line count in heatmap mode
- Edge types: solid for imports, dashed for API calls
- Controls: zoom, pan, fit-view, minimap
- Performance: Use React Flow's built-in virtualization for 1000+ nodes

#### 2. Layout Engine Integration

**Responsibility:** Automatically organize nodes using elkjs

**Interface:**
```typescript
interface LayoutEngine {
  calculateLayout(
    nodes: Node[],
    edges: Edge[],
    options: LayoutOptions
  ): Promise<{ nodes: Node[]; edges: Edge[] }>;
}

interface LayoutOptions {
  algorithm: 'layered' | 'force' | 'mrtree';
  direction: 'DOWN' | 'RIGHT';
  spacing: { node: number; rank: number };
}
```

**Implementation Details:**
- Use elkjs with layered algorithm (Sugiyama-based)
- Default direction: TOP to BOTTOM
- Node spacing: 80px horizontal, 100px vertical
- Group nodes by directory structure
- Animate layout changes over 500ms
- Research shows elkjs performs better than dagre for large graphs ([source](https://medium.com/@armanaryanpour/auto-layout-positioning-in-react-flow-using-elkjs-eclipse-layout-kernel-with-typescript-and-6389a2cc0119))

#### 3. Interactive Sidebar

**Responsibility:** Display detailed file information

**Interface:**
```typescript
interface SidebarProps {
  selectedNode: Node | null;
  fileDetails: FileDetails;
  onClose: () => void;
}

interface FileDetails {
  filePath: string;
  purpose: string;
  inwardDeps: Dependency[];
  outwardDeps: Dependency[];
  codeSnippet: string;
  complexity: number;
}
```

**Implementation Details:**
- Slide-in panel from right side
- Syntax highlighting using Prism.js
- Collapsible sections for dependencies
- Click dependency to navigate to that node
- Close on Escape key or outside click

#### 4. Chatbot Assistant

**Responsibility:** AI-powered conversational interface for code understanding

**Interface:**
```typescript
interface ChatbotProps {
  fileId: string;
  onClose: () => void;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}
```

**Implementation Details:**
- Chat interface with message history
- Send file context with each message
- Display dependency information when relevant
- Markdown rendering for code blocks in responses
- Auto-scroll to latest message

### API Endpoints (Django Ninja)

```python
# POST /api/projects
@api.post("/projects", response=ProjectResponse)
def create_project(request, payload: ProjectCreate):
    """
    Initiate repository analysis.
    Returns project ID and SSE endpoint.
    """

# GET /api/projects/{project_id}/status
@api.get("/projects/{project_id}/status")
def get_project_status(request, project_id: int):
    """Get current processing status"""

# GET /api/projects/{project_id}/graph
@api.get("/projects/{project_id}/graph", response=GraphData)
def get_graph_data(request, project_id: int):
    """
    Return all nodes and edges for visualization.
    Includes file metadata and dependencies.
    """

# GET /api/files/{file_id}
@api.get("/files/{file_id}", response=FileDetails)
def get_file_details(request, file_id: int):
    """Get detailed information for specific file"""

# POST /api/chat
@api.post("/api/chat", response=ChatResponse)
def chat(request, payload: ChatRequest):
    """
    Send message to AI chatbot about specific file.
    Returns AI-generated response.
    """

# GET /api/projects/{project_id}/progress (SSE)
def project_progress_stream(request, project_id: int):
    """
    Server-Sent Events endpoint for real-time progress.
    Streams: cloning, parsing, analyzing, complete.
    """
```

## Data Models

### PostgreSQL Schema

```python
class Project(models.Model):
    """Repository project"""
    github_url = models.URLField(unique=True)
    repo_name = models.CharField(max_length=255)
    repo_owner = models.CharField(max_length=255)
    branch = models.CharField(max_length=255, default='main')
    commit_hash = models.CharField(max_length=40)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('cloning', 'Cloning'),
            ('parsing', 'Parsing'),
            ('analyzing', 'Analyzing'),
            ('complete', 'Complete'),
            ('failed', 'Failed'),
        ]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)

class FileNode(models.Model):
    """Individual file in repository"""
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='files'
    )
    file_path = models.CharField(max_length=512)
    file_type = models.CharField(
        max_length=20,
        choices=[
            ('frontend', 'Frontend'),
            ('backend', 'Backend'),
            ('config', 'Config'),
            ('model', 'Model'),
            ('other', 'Other'),
        ]
    )
    content = models.TextField()
    content_hash = models.CharField(max_length=64)  # SHA256
    line_count = models.IntegerField(default=0)
    
    # AI-generated fields
    ai_purpose = models.TextField(null=True, blank=True)
    ai_logic_flow = models.TextField(null=True, blank=True)
    ai_external_calls = models.JSONField(default=list)
    ai_complexity_score = models.IntegerField(null=True, blank=True)
    ai_analyzed_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('project', 'file_path')
        indexes = [
            models.Index(fields=['project', 'file_type']),
            models.Index(fields=['content_hash']),
        ]

class Dependency(models.Model):
    """Relationship between files"""
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='dependencies'
    )
    source_file = models.ForeignKey(
        FileNode,
        on_delete=models.CASCADE,
        related_name='outward_dependencies'
    )
    target_file = models.ForeignKey(
        FileNode,
        on_delete=models.CASCADE,
        related_name='inward_dependencies'
    )
    dependency_type = models.CharField(
        max_length=20,
        choices=[
            ('import', 'Import'),
            ('api_call', 'API Call'),
            ('bridge', 'Bridge'),
        ]
    )
    line_number = models.IntegerField(null=True, blank=True)
    confidence = models.FloatField(default=1.0)  # 0.0 to 1.0
    
    class Meta:
        unique_together = ('source_file', 'target_file', 'dependency_type')
        indexes = [
            models.Index(fields=['project', 'dependency_type']),
        ]
```

### Redis Cache Structure

```python
# AI Analysis Cache
# Key: f"ai_analysis:{content_hash}"
# Value: JSON serialized FileAnalysis
# TTL: 7 days

# Graph Layout Cache
# Key: f"graph_layout:{project_id}:{commit_hash}"
# Value: JSON serialized layout positions
# TTL: 24 hours

# Project Processing Lock
# Key: f"processing_lock:{project_id}"
# Value: "1"
# TTL: 1 hour
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Repository Cloning Idempotence

*For any* valid GitHub URL, cloning the same repository twice with the same commit hash should produce identical file structures and content hashes.

**Validates: Requirements 1.1, 1.2**

### Property 2: File Categorization Consistency

*For any* file path, the AST Parser should always categorize it to the same file type (Frontend/Backend/Config/Other) regardless of when the categorization occurs.

**Validates: Requirements 2.5**

### Property 3: Dependency Transitivity

*For any* three files A, B, and C, if A imports B and B imports C, then the graph should contain edges A→B and B→C, and path-finding should discover the transitive relationship A→B→C.

**Validates: Requirements 9.4**

### Property 4: Bridge Detection Symmetry

*For any* API endpoint string in a React file that matches a Django URL pattern, the Bridge Engine should create exactly one Dependency edge with type 'bridge', and this edge should appear in both the source file's outward dependencies and the target file's inward dependencies.

**Validates: Requirements 3.3**

### Property 5: AI Analysis Caching Round-Trip

*For any* file content, if the AI Agent analyzes it and caches the result, then requesting analysis of identical content should return the cached result without calling the Gemini API, and the returned analysis should be equivalent to the original.

**Validates: Requirements 7.4, 15.2**

### Property 6: Node Filtering Preservation

*For any* set of active filters (hide node_modules, hide tests, hide stylesheets), applying the filters should preserve all edges between visible nodes, and removing all filters should restore the complete original graph.

**Validates: Requirements 9.1, 9.2, 9.3**

### Property 7: Graph Layout Determinism

*For any* set of nodes and edges, running the layout algorithm multiple times with the same parameters should produce the same node positions (within floating-point tolerance).

**Validates: Requirements 6.1, 6.2**

### Property 8: Dependency Count Invariant

*For any* FileNode, the sum of its inward_dependencies count and outward_dependencies count should equal the total number of Dependency records where it appears as either source or target.

**Validates: Requirements 4.3**

### Property 9: Progress Streaming Completeness

*For any* repository processing session, the SSE stream should emit status updates in the correct order (Cloning → Parsing → Analyzing → Complete), and the final message should always be either "Complete" or an error message.

**Validates: Requirements 12.1, 12.2, 12.4**

### Property 10: Temporary Directory Cleanup

*For any* completed or failed project, the temporary clone directory should be deleted within 5 minutes of completion, and no orphaned directories should exist for more than 1 hour.

**Validates: Requirements 13.1, 13.2**

### Property 11: URL Validation Rejection

*For any* malformed or malicious GitHub URL (containing special characters, command injection attempts, or invalid formats), the Repo Processor should reject it and return a descriptive error without attempting to clone.

**Validates: Requirements 1.3, 13.5**

### Property 12: Chatbot Context Consistency

*For any* file and conversation history, asking the same question twice in the same session should produce semantically similar responses that reference the same dependencies and code sections.

**Validates: Requirements 11.2, 11.4**

### Property 13: API Response Pagination Correctness

*For any* project with more than 1000 files, requesting paginated graph data should return all nodes and edges exactly once across all pages, with no duplicates or omissions.

**Validates: Requirements 15.5**

### Property 14: Syntax Error Resilience

*For any* repository containing files with syntax errors, the AST Parser should log the errors and continue processing other files, and the final graph should include all successfully parsed files.

**Validates: Requirements 2.4**

### Property 15: Heatmap Size Scaling Monotonicity

*For any* two files A and B, if A has more lines of code than B, then in heatmap mode, node A should be rendered larger than node B.

**Validates: Requirements 10.3**

## Error Handling

### Backend Error Handling

**Repository Cloning Errors:**
- Invalid URL: Return 400 with descriptive message
- Repository not found: Return 404
- Authentication required: Return 401 with instructions
- Repository too large: Return 413 with size limit
- Network timeout: Retry 3 times, then return 504

**Parsing Errors:**
- Syntax errors: Log and continue with other files
- Unsupported file types: Skip silently
- Binary files: Skip with debug log
- Permission errors: Log and continue

**AI API Errors:**
- Rate limit: Exponential backoff, max 3 retries
- Invalid response: Log and mark analysis as failed
- Timeout: Retry with shorter content
- API key invalid: Return 500 with admin notification

**Database Errors:**
- Unique constraint violation: Return 409
- Foreign key violation: Return 400
- Connection timeout: Retry with exponential backoff
- Transaction deadlock: Retry up to 3 times

### Frontend Error Handling

**Network Errors:**
- API timeout: Show retry button
- Connection lost: Show reconnect message
- SSE disconnection: Attempt reconnection

**Rendering Errors:**
- Too many nodes: Show warning and enable pagination
- Layout calculation timeout: Fall back to simple grid layout
- Invalid graph data: Show error message and reload option

**User Input Errors:**
- Invalid GitHub URL: Show inline validation error
- Empty search: Clear highlights
- Invalid filter combination: Disable conflicting filters

## Testing Strategy

### Unit Testing

**Backend Unit Tests (pytest):**
- Test each component in isolation with mocked dependencies
- Test URL validation with valid and invalid inputs
- Test AST parsing with sample Python and JavaScript files
- Test bridge detection with known frontend-backend pairs
- Test error handling for all failure scenarios
- Test database models and constraints
- Test API endpoints with various payloads

**Frontend Unit Tests (Jest + React Testing Library):**
- Test component rendering with various props
- Test user interactions (clicks, drags, keyboard)
- Test filter logic and state management
- Test search functionality
- Test sidebar open/close behavior
- Test chatbot message handling

### Property-Based Testing

**Testing Framework:** Use Hypothesis for Python backend tests and fast-check for TypeScript frontend tests.

**Test Configuration:** Each property test should run minimum 100 iterations to ensure comprehensive coverage through randomization.

**Backend Property Tests:**

**Property Test 1: Repository Cloning Idempotence**
- Generate random valid GitHub URLs
- Clone twice and compare file structures
- **Feature: repo-graph, Property 1: Repository Cloning Idempotence**

**Property Test 2: File Categorization Consistency**
- Generate random file paths
- Categorize multiple times and verify consistency
- **Feature: repo-graph, Property 2: File Categorization Consistency**

**Property Test 3: Dependency Transitivity**
- Generate random dependency graphs
- Verify transitive relationships
- **Feature: repo-graph, Property 3: Dependency Transitivity**

**Property Test 4: Bridge Detection Symmetry**
- Generate random API calls and URL patterns
- Verify bidirectional dependency relationships
- **Feature: repo-graph, Property 4: Bridge Detection Symmetry**

**Property Test 5: AI Analysis Caching Round-Trip**
- Generate random file content
- Verify cache hit returns identical analysis
- **Feature: repo-graph, Property 5: AI Analysis Caching Round-Trip**

**Property Test 6: Node Filtering Preservation**
- Generate random graphs and filter combinations
- Verify edge preservation and restoration
- **Feature: repo-graph, Property 6: Node Filtering Preservation**

**Property Test 7: Graph Layout Determinism**
- Generate random node/edge sets
- Run layout multiple times and compare positions
- **Feature: repo-graph, Property 7: Graph Layout Determinism**

**Property Test 8: Dependency Count Invariant**
- Generate random dependency relationships
- Verify count consistency
- **Feature: repo-graph, Property 8: Dependency Count Invariant**

**Property Test 9: Progress Streaming Completeness**
- Simulate random processing scenarios
- Verify message order and completeness
- **Feature: repo-graph, Property 9: Progress Streaming Completeness**

**Property Test 10: Temporary Directory Cleanup**
- Create random temporary directories
- Verify cleanup timing
- **Feature: repo-graph, Property 10: Temporary Directory Cleanup**

**Property Test 11: URL Validation Rejection**
- Generate random malformed URLs
- Verify all are rejected
- **Feature: repo-graph, Property 11: URL Validation Rejection**

**Property Test 12: Chatbot Context Consistency**
- Generate random questions and file contexts
- Verify response consistency
- **Feature: repo-graph, Property 12: Chatbot Context Consistency**

**Property Test 13: API Response Pagination Correctness**
- Generate random large datasets
- Verify pagination completeness
- **Feature: repo-graph, Property 13: API Response Pagination Correctness**

**Property Test 14: Syntax Error Resilience**
- Generate random files with syntax errors
- Verify parser continues processing
- **Feature: repo-graph, Property 14: Syntax Error Resilience**

**Property Test 15: Heatmap Size Scaling Monotonicity**
- Generate random files with varying line counts
- Verify size ordering
- **Feature: repo-graph, Property 15: Heatmap Size Scaling Monotonicity**

### Integration Testing

- Test complete workflow from URL submission to graph rendering
- Test SSE streaming with real backend
- Test AI API integration with actual Gemini calls (use test API key)
- Test database transactions and rollbacks
- Test Celery task execution
- Test Redis caching behavior

### Performance Testing

- Load test with repositories of varying sizes (10, 100, 1000 files)
- Measure graph rendering performance with 1000+ nodes
- Test concurrent repository processing (5 simultaneous)
- Measure AI API response times
- Test database query performance with large datasets

### Security Testing

- Test URL validation against injection attacks
- Test API authentication and authorization
- Test rate limiting on API endpoints
- Test input sanitization for all user inputs
- Test CORS configuration
- Test temporary file cleanup security

### Testing Best Practices

- Use factories for test data generation (factory_boy for Django)
- Mock external services (GitHub, Gemini API) in unit tests
- Use test databases that mirror production schema
- Implement CI/CD pipeline with automated test runs
- Maintain test coverage above 80%
- Write tests before implementing features (TDD where appropriate)
- Property tests should focus on universal correctness properties
- Unit tests should focus on specific examples and edge cases
- Both testing approaches are complementary and necessary

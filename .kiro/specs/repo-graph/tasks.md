# Implementation Plan: RepoGraph

## Overview

This implementation plan breaks down the RepoGraph system into discrete, incremental tasks. The approach follows a bottom-up strategy: starting with database models and core services, then building API endpoints, and finally implementing the frontend visualization. Each task builds on previous work, ensuring continuous integration and early validation through testing.

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create Django project with PostgreSQL configuration
  - Create React project with TypeScript and Tailwind CSS
  - Install backend dependencies: Django, Django Ninja, GitPython, Celery, Redis, google-generativeai, pytest, hypothesis
  - Install frontend dependencies: React Flow, elkjs, Prism.js, Tailwind CSS, fast-check, jest
  - Configure environment variables for database, Redis, and Gemini API key
  - Set up CORS middleware for Django to allow React frontend requests
  - _Requirements: 14.5, 15.1_

- [x] 2. Implement database models and migrations
  - [x] 2.1 Create Project model with status field and metadata
    - Define model with github_url, repo_name, repo_owner, branch, commit_hash, status, timestamps
    - Add status choices: pending, cloning, parsing, analyzing, complete, failed
    - _Requirements: 4.1, 1.2_
  
  - [x] 2.2 Create FileNode model with AI analysis fields
    - Define model with project FK, file_path, file_type, content, content_hash, line_count
    - Add AI fields: ai_purpose, ai_logic_flow, ai_external_calls, ai_complexity_score
    - Add unique constraint on (project, file_path)
    - Add indexes on project+file_type and content_hash
    - _Requirements: 4.2, 7.3_
  
  - [x] 2.3 Create Dependency model with self-referencing relationships
    - Define model with project FK, source_file FK, target_file FK
    - Add dependency_type choices: import, api_call, bridge
    - Add confidence field (0.0 to 1.0)
    - Add unique constraint on (source_file, target_file, dependency_type)
    - Configure cascade delete behavior
    - _Requirements: 4.3, 4.4_
  
  - [ ]* 2.4 Write property test for Dependency count invariant
    - **Property 8: Dependency Count Invariant**
    - **Validates: Requirements 4.3**
  
  - [x] 2.5 Run migrations and verify database schema
    - Generate and apply Django migrations
    - Verify all tables, indexes, and constraints created correctly
    - _Requirements: 4.5_

- [x] 3. Implement Repo Processor service
  - [x] 3.1 Create RepoProcessor class with URL validation
    - Implement validate_url() method with regex pattern for GitHub URLs
    - Implement sanitization to prevent command injection
    - _Requirements: 1.3, 13.5_
  
  - [ ]* 3.2 Write property test for URL validation rejection
    - **Property 11: URL Validation Rejection**
    - **Validates: Requirements 1.3, 13.5**
  
  - [x] 3.3 Implement clone_repository() method
    - Use GitPython to clone repository to /tmp/repograph/{project_id}/
    - Add size check before cloning (reject > 500MB)
    - Extract metadata: repo name, owner, branch, commit hash
    - _Requirements: 1.1, 1.2, 1.5_
  
  - [ ]* 3.4 Write property test for repository cloning idempotence
    - **Property 1: Repository Cloning Idempotence**
    - **Validates: Requirements 1.1, 1.2**
  
  - [x] 3.5 Implement cleanup_temp_directory() method
    - Delete temporary clone directory
    - Handle permission errors gracefully
    - _Requirements: 13.1_
  
  - [ ]* 3.6 Write unit tests for error handling
    - Test invalid URL formats
    - Test repository not found (404)
    - Test repository too large (413)
    - _Requirements: 1.3, 1.5_

- [ ] 4. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Implement AST Parser service
  - [x] 5.1 Create ASTParser class with file categorization
    - Implement categorize_file() method using file extension and path patterns
    - Define rules for Frontend, Backend, Config, Model, Other
    - _Requirements: 2.5_
  
  - [ ]* 5.2 Write property test for file categorization consistency
    - **Property 2: File Categorization Consistency**
    - **Validates: Requirements 2.5**
  
  - [x] 5.3 Implement parse_python() method using ast module
    - Use ast.parse() and ast.walk() to extract imports, functions, classes
    - Handle syntax errors gracefully and log them
    - _Requirements: 2.1, 2.4_
  
  - [x] 5.4 Implement parse_javascript() method using regex
    - Extract import statements using regex patterns
    - Identify API calls (axios, fetch) with URL patterns
    - _Requirements: 2.2_
  
  - [x] 5.5 Implement parse_file() orchestrator method
    - Determine file type and call appropriate parser
    - Return ParseResult with imports, definitions, API calls
    - Calculate line count
    - _Requirements: 2.3_
  
  - [ ]* 5.6 Write property test for syntax error resilience
    - **Property 14: Syntax Error Resilience**
    - **Validates: Requirements 2.4**
  
  - [ ]* 5.7 Write unit tests for Python and JavaScript parsing
    - Test with sample Python files containing imports, functions, classes
    - Test with sample React files containing API calls
    - Test edge cases: empty files, comments only, malformed syntax
    - _Requirements: 2.1, 2.2_

- [x] 6. Implement Bridge Engine service
  - [x] 6.1 Create BridgeEngine class with URL pattern extraction
    - Implement extract_django_urls() to parse urls.py files
    - Use regex to extract path() and re_path() patterns
    - Convert Django URL patterns to regex for matching
    - _Requirements: 3.2_
  
  - [x] 6.2 Implement match_url_pattern() method
    - Match API call strings against Django URL patterns
    - Handle both absolute and relative paths
    - Assign confidence scores based on match quality
    - _Requirements: 3.3, 3.4_
  
  - [x] 6.3 Implement find_bridges() orchestrator method
    - Iterate through frontend files and extract API calls
    - Match against backend URL patterns
    - Create BridgeConnection objects for matches
    - _Requirements: 3.1, 3.5_
  
  - [ ]* 6.4 Write property test for bridge detection symmetry
    - **Property 4: Bridge Detection Symmetry**
    - **Validates: Requirements 3.3**
  
  - [ ]* 6.5 Write unit tests for bridge detection
    - Test with known frontend-backend pairs
    - Test with various URL formats (absolute, relative)
    - Test confidence scoring
    - _Requirements: 3.1, 3.2, 3.3_

- [ ] 7. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 8. Implement AI Agent service with Redis caching
  - [x] 8.1 Set up Redis connection and cache utilities
    - Configure Redis client with connection pooling
    - Implement cache key generation using SHA256 hash
    - Set TTL to 7 days for AI analysis cache
    - _Requirements: 7.4, 15.2_
  
  - [x] 8.2 Create AIAgent class with Gemini API integration
    - Initialize Google Gemini client with API key
    - Define JSON schema for FileAnalysis structured output
    - Implement retry logic with exponential backoff (3 attempts)
    - _Requirements: 7.1, 7.5_
  
  - [x] 8.3 Implement analyze_file() method with caching
    - Generate content hash and check Redis cache
    - If cache miss, send request to Gemini API with structured output
    - Parse JSON response into FileAnalysis object
    - Store result in Redis cache
    - _Requirements: 7.2, 7.3, 7.4_
  
  - [ ]* 8.4 Write property test for AI analysis caching round-trip
    - **Property 5: AI Analysis Caching Round-Trip**
    - **Validates: Requirements 7.4, 15.2**
  
  - [x] 8.5 Implement generate_chat_response() method
    - Build prompt with file content, dependencies, and conversation history
    - Send to Gemini API and return response
    - _Requirements: 11.2, 11.3_
  
  - [ ]* 8.6 Write property test for chatbot context consistency
    - **Property 12: Chatbot Context Consistency**
    - **Validates: Requirements 11.2, 11.4**
  
  - [ ]* 8.7 Write unit tests for AI service
    - Test cache hit and miss scenarios
    - Test retry logic on API errors
    - Test structured output parsing
    - Mock Gemini API responses
    - _Requirements: 7.1, 7.2, 7.5_

- [x] 9. Implement background task processing with Celery
  - [x] 9.1 Configure Celery with Redis as broker and result backend
    - Set up Celery app with Django integration
    - Configure task routing and concurrency limits (5 simultaneous)
    - _Requirements: 13.3_
  
  - [x] 9.2 Create process_repository Celery task
    - Orchestrate: clone → parse → analyze → cleanup workflow
    - Update Project status at each stage
    - Emit progress updates for SSE streaming
    - Handle errors and update Project.error_message
    - _Requirements: 1.1, 2.3, 7.3, 12.2_
  
  - [x] 9.3 Implement cleanup_temp_directories scheduled task
    - Run every hour to clean up orphaned directories older than 1 hour
    - Delete directories for completed/failed projects older than 5 minutes
    - _Requirements: 13.1, 13.2_
  
  - [ ]* 9.4 Write property test for temporary directory cleanup
    - **Property 10: Temporary Directory Cleanup**
    - **Validates: Requirements 13.1, 13.2**
  
  - [ ]* 9.5 Write property test for progress streaming completeness
    - **Property 9: Progress Streaming Completeness**
    - **Validates: Requirements 12.1, 12.2, 12.4**

- [ ] 10. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 11. Implement Django Ninja API endpoints
  - [x] 11.1 Create POST /api/projects endpoint
    - Accept ProjectCreate schema with github_url
    - Validate URL using RepoProcessor
    - Create Project record with status='pending'
    - Trigger process_repository Celery task
    - Return project ID and SSE endpoint URL
    - _Requirements: 14.1_
  
  - [x] 11.2 Create GET /api/projects/{id}/status endpoint
    - Return current Project status and progress percentage
    - Include error_message if status is 'failed'
    - _Requirements: 14.1_
  
  - [x] 11.3 Create GET /api/projects/{id}/graph endpoint
    - Query all FileNodes and Dependencies for project
    - Use select_related and prefetch_related for optimization
    - Implement pagination for projects with > 1000 files
    - Return GraphData schema with nodes and edges
    - _Requirements: 14.2, 15.4, 15.5_
  
  - [ ]* 11.4 Write property test for API response pagination correctness
    - **Property 13: API Response Pagination Correctness**
    - **Validates: Requirements 15.5**
  
  - [x] 11.5 Create GET /api/files/{id} endpoint
    - Return FileDetails with file path, AI analysis, dependencies
    - Include inward and outward dependencies
    - _Requirements: 14.3_
  
  - [x] 11.6 Create POST /api/chat endpoint
    - Accept ChatRequest with file_id and user message
    - Load file content and dependencies
    - Call AIAgent.generate_chat_response()
    - Return ChatResponse with AI message
    - _Requirements: 11.1, 11.2, 14.4_
  
  - [x] 11.7 Create GET /api/projects/{id}/progress SSE endpoint
    - Establish Server-Sent Events connection
    - Stream progress updates from Celery task
    - Send status messages: cloning, parsing, analyzing, complete
    - Close connection on completion or error
    - _Requirements: 12.1, 12.3, 12.5_
  
  - [ ]* 11.8 Write unit tests for all API endpoints
    - Test successful requests with valid data
    - Test error responses (400, 404, 413, 500)
    - Test pagination behavior
    - Test SSE streaming
    - _Requirements: 14.1, 14.2, 14.3, 14.4_

- [x] 12. Implement React frontend project structure
  - [x] 12.1 Set up React app with TypeScript and Tailwind CSS
    - Configure TypeScript with strict mode
    - Set up Tailwind CSS with custom color palette
    - Create folder structure: components/, services/, hooks/, types/
    - _Requirements: 5.1_
  
  - [x] 12.2 Create API service layer
    - Implement functions for all API endpoints
    - Add error handling and retry logic
    - Configure base URL from environment variable
    - _Requirements: 14.1, 14.2, 14.3, 14.4_
  
  - [x] 12.3 Create TypeScript types and interfaces
    - Define Node, Edge, FileDetails, GraphFilters types
    - Define API request/response types
    - _Requirements: 5.1, 8.1_

- [x] 13. Implement Graph Canvas component with React Flow
  - [x] 13.1 Create custom FileNode component
    - Implement color coding: Blue (Frontend), Green (Backend), Yellow (Config), Purple (Model)
    - Add node label with file name
    - Make nodes clickable
    - _Requirements: 5.2_
  
  - [x] 13.2 Implement GraphCanvas component with React Flow
    - Set up React Flow with custom node types
    - Implement pan, zoom, and drag interactions
    - Add minimap in bottom-right corner
    - Add zoom-to-fit and zoom-to-selection controls
    - _Requirements: 5.3, 5.4, 5.5, 10.1, 10.2_
  
  - [x] 13.3 Implement edge rendering with types
    - Render solid edges for imports
    - Render dashed animated edges for API calls/bridges
    - Add edge labels showing dependency type
    - _Requirements: 5.5, 10.5_
  
  - [ ]* 13.4 Write unit tests for GraphCanvas component
    - Test node rendering with various file types
    - Test user interactions (click, drag, zoom)
    - Test minimap and controls
    - _Requirements: 5.1, 5.2, 5.3_

- [x] 14. Implement Layout Engine with elkjs
  - [x] 14.1 Create LayoutEngine utility with elkjs integration
    - Configure elkjs with layered algorithm
    - Set direction to TOP-to-BOTTOM
    - Configure node spacing: 80px horizontal, 100px vertical
    - _Requirements: 6.1, 6.2_
  
  - [x] 14.2 Implement calculateLayout() method
    - Convert React Flow nodes/edges to elk graph format
    - Run elk layout algorithm
    - Convert elk positions back to React Flow format
    - _Requirements: 6.3_
  
  - [x] 14.3 Integrate layout engine with GraphCanvas
    - Apply layout on initial graph load
    - Animate node transitions over 500ms
    - Add "Re-layout" button to recalculate
    - _Requirements: 6.4, 6.5_
  
  - [ ]* 14.4 Write property test for graph layout determinism
    - **Property 7: Graph Layout Determinism**
    - **Validates: Requirements 6.1, 6.2**

- [ ] 15. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 16. Implement filtering and search functionality
  - [x] 16.1 Create GraphFilters component with toggle switches
    - Add toggles for: Hide node_modules, Hide tests, Hide stylesheets
    - Implement filter state management
    - _Requirements: 9.1, 9.2, 9.3_
  
  - [x] 16.2 Implement filter logic in GraphCanvas
    - Filter nodes based on active filters
    - Preserve edges between visible nodes
    - Update React Flow nodes/edges on filter change
    - _Requirements: 9.1, 9.2, 9.3_
  
  - [ ]* 16.3 Write property test for node filtering preservation
    - **Property 6: Node Filtering Preservation**
    - **Validates: Requirements 9.1, 9.2, 9.3**
  
  - [x] 16.4 Implement workflow search functionality
    - Add search input for two file names
    - Calculate shortest path between nodes using graph traversal
    - Highlight path nodes and edges
    - _Requirements: 9.4_
  
  - [ ]* 16.5 Write property test for dependency transitivity
    - **Property 3: Dependency Transitivity**
    - **Validates: Requirements 9.4**
  
  - [x] 16.6 Implement file name search with live filtering
    - Add search input that filters visible nodes by name
    - Update graph in real-time as user types
    - _Requirements: 9.5_

- [x] 17. Implement Interactive Sidebar component
  - [x] 17.1 Create Sidebar component with slide-in animation
    - Implement slide-in from right side
    - Add close button and Escape key handler
    - Close on outside click
    - _Requirements: 8.5_
  
  - [x] 17.2 Display file details and AI analysis
    - Show file path and AI-generated purpose (3 sentences)
    - Display complexity score with visual indicator
    - _Requirements: 8.1, 8.2_
  
  - [x] 17.3 Implement dependency lists
    - Display inward dependencies (files that import this file)
    - Display outward dependencies (files this file imports)
    - Make dependencies clickable to navigate to that node
    - _Requirements: 8.2, 8.3_
  
  - [x] 17.4 Add code snippet viewer with syntax highlighting
    - Use Prism.js for syntax highlighting
    - Display first 50 lines of code
    - Add "View Full File" button
    - _Requirements: 8.4_
  
  - [ ]* 17.5 Write unit tests for Sidebar component
    - Test rendering with file details
    - Test close interactions
    - Test dependency navigation
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

- [x] 18. Implement Chatbot Assistant component
  - [x] 18.1 Create Chatbot component with message interface
    - Implement chat UI with message list and input
    - Display user and assistant messages with different styling
    - Add auto-scroll to latest message
    - _Requirements: 11.1_
  
  - [x] 18.2 Integrate with chat API endpoint
    - Send user messages to POST /api/chat
    - Display AI responses with markdown rendering
    - Show loading indicator while waiting for response
    - _Requirements: 11.2, 11.3_
  
  - [x] 18.3 Display dependency context in chat
    - Show file dependencies in chat interface
    - Allow AI to reference specific dependencies in responses
    - _Requirements: 11.4_
  
  - [x] 18.4 Implement conversation history management
    - Maintain message history for session
    - Clear history on file change
    - _Requirements: 11.5_
  
  - [ ]* 18.5 Write unit tests for Chatbot component
    - Test message sending and receiving
    - Test markdown rendering
    - Test conversation history
    - _Requirements: 11.1, 11.2, 11.5_

- [x] 19. Implement heatmap overlay feature
  - [x] 19.1 Add heatmap toggle to controls
    - Add toggle switch for heatmap mode
    - Implement state management for heatmap
    - _Requirements: 10.3_
  
  - [x] 19.2 Implement node size scaling based on line count
    - Calculate node size proportional to line count
    - Apply size to custom node component
    - Ensure minimum and maximum size limits
    - _Requirements: 10.3_
  
  - [ ]* 19.3 Write property test for heatmap size scaling monotonicity
    - **Property 15: Heatmap Size Scaling Monotonicity**
    - **Validates: Requirements 10.3**
  
  - [x] 19.4 (Optional) Implement commit frequency heatmap
    - Query Git history for commit counts per file
    - Scale node size based on commit frequency
    - Add toggle to switch between line count and commit frequency
    - _Requirements: 10.4_

- [x] 20. Implement progress streaming with SSE
  - [x] 20.1 Create SSE hook for progress updates
    - Implement useSSE custom hook with EventSource API
    - Handle connection, message, and error events
    - Implement reconnection logic on disconnect
    - _Requirements: 12.1, 12.5_
  
  - [x] 20.2 Create ProgressIndicator component
    - Display current status message (Cloning, Parsing, Analyzing)
    - Show progress percentage
    - Display error messages if processing fails
    - _Requirements: 12.2, 12.3_
  
  - [x] 20.3 Integrate progress streaming with project creation
    - Establish SSE connection after creating project
    - Update UI in real-time with progress
    - Redirect to graph view on completion
    - _Requirements: 12.4_
  
  - [ ]* 20.4 Write unit tests for SSE integration
    - Test connection establishment
    - Test message handling
    - Test reconnection logic
    - Mock EventSource API
    - _Requirements: 12.1, 12.5_

- [ ] 21. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 22. Implement main application flow and routing
  - [x] 22.1 Create HomePage component with URL input
    - Add GitHub URL input field with validation
    - Add submit button to create project
    - Display error messages for invalid URLs
    - _Requirements: 1.1, 1.3_
  
  - [x] 22.2 Create GraphPage component
    - Integrate GraphCanvas, Sidebar, Chatbot, Filters, Search
    - Fetch graph data from API on mount
    - Handle loading and error states
    - _Requirements: 5.1, 8.1, 9.1, 11.1_
  
  - [x] 22.3 Set up React Router with routes
    - Route "/" to HomePage
    - Route "/projects/:id" to GraphPage
    - Add 404 page for invalid routes
    - _Requirements: 14.1, 14.2_
  
  - [ ]* 22.4 Write integration tests for main flow
    - Test URL submission and project creation
    - Test navigation to graph page
    - Test complete user workflow
    - _Requirements: 1.1, 5.1, 14.1_

- [x] 23. Implement error handling and user feedback
  - [x] 23.1 Create ErrorBoundary component
    - Catch React rendering errors
    - Display user-friendly error message
    - Add "Reload" button
    - _Requirements: Error Handling section_
  
  - [x] 23.2 Add toast notifications for user actions
    - Show success messages (project created, layout applied)
    - Show error messages (API failures, network errors)
    - Auto-dismiss after 5 seconds
    - _Requirements: Error Handling section_
  
  - [x] 23.3 Implement loading states for all async operations
    - Show spinners during API calls
    - Show skeleton loaders for graph rendering
    - Disable buttons during processing
    - _Requirements: Error Handling section_

- [x] 24. Performance optimization and caching
  - [x] 24.1 Implement graph layout caching in Redis
    - Cache calculated layout positions with project_id and commit_hash
    - Set TTL to 24 hours
    - Check cache before running layout algorithm
    - _Requirements: 15.3_
  
  - [x] 24.2 Optimize database queries with select_related and prefetch_related
    - Add query optimization to graph endpoint
    - Reduce N+1 query problems
    - Add database query logging in development
    - _Requirements: 15.4_
  
  - [x] 24.3 Implement React Flow virtualization for large graphs
    - Enable React Flow's built-in virtualization
    - Test with 1000+ node graphs
    - Add warning for very large graphs (> 2000 nodes)
    - _Requirements: 15.5_
  
  - [ ]* 24.4 Write performance tests
    - Test graph rendering with 100, 500, 1000 nodes
    - Measure layout calculation time
    - Test concurrent repository processing
    - _Requirements: Performance Testing section_

- [x] 25. Security hardening and final testing
  - [x] 25.1 Implement rate limiting on API endpoints
    - Add rate limiting middleware (10 requests per minute per IP)
    - Return 429 Too Many Requests on limit exceeded
    - _Requirements: 13.3_
  
  - [x] 25.2 Add input sanitization for all user inputs
    - Sanitize GitHub URLs
    - Sanitize chat messages
    - Sanitize search queries
    - _Requirements: 13.5_
  
  - [x] 25.3 Configure CORS properly
    - Allow only frontend origin
    - Set appropriate CORS headers
    - _Requirements: Security Testing section_
  
  - [ ]* 25.4 Write security tests
    - Test URL injection attempts
    - Test rate limiting
    - Test CORS configuration
    - _Requirements: Security Testing section_

- [ ] 26. Final checkpoint and deployment preparation
  - Ensure all tests pass, ask the user if questions arise.
  - Verify all requirements are implemented
  - Run full test suite (unit, property, integration)
  - Check test coverage (target: 80%+)
  - Review error handling and logging
  - Prepare deployment documentation

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at major milestones
- Property tests validate universal correctness properties across all inputs
- Unit tests validate specific examples, edge cases, and error conditions
- Both testing approaches are complementary and necessary for comprehensive coverage
- The implementation follows a bottom-up approach: models → services → APIs → frontend
- Early integration of testing ensures code quality throughout development

# Requirements Document

## Introduction

RepoGraph is an AI-powered GitHub repository visualizer and logic mapper that enables developers to understand codebases through interactive 2D graph visualization. The system clones GitHub repositories, parses their structure and dependencies, uses AI to generate insights, and presents an interactive visual map showing file relationships, logic flow, and cross-stack connections between frontend and backend code.

## Glossary

- **RepoGraph_System**: The complete full-stack application including frontend, backend, and AI services
- **Repo_Processor**: Backend service responsible for cloning and managing GitHub repositories
- **AST_Parser**: Service that extracts code structure using Abstract Syntax Tree analysis
- **Bridge_Engine**: Component that identifies connections between React frontend and Django backend endpoints
- **Graph_Canvas**: Interactive React Flow visualization component
- **Layout_Engine**: Algorithm that organizes nodes into readable hierarchical structure
- **AI_Agent**: Service that analyzes code files and generates insights using LLM APIs
- **FileNode**: Database entity representing a single file in the repository
- **Dependency_Edge**: Relationship between two FileNodes showing import or reference connections
- **Interactive_Sidebar**: UI panel displaying detailed information about selected nodes
- **Chatbot_Assistant**: AI-powered conversational interface for code understanding

## Requirements

### Requirement 1: GitHub Repository Input and Processing

**User Story:** As a developer, I want to input a GitHub repository URL, so that the system can analyze and visualize its structure.

#### Acceptance Criteria

1. WHEN a user provides a valid GitHub repository URL, THE Repo_Processor SHALL clone the repository to a temporary directory
2. WHEN the repository is successfully cloned, THE Repo_Processor SHALL extract metadata including repository name, owner, and branch information
3. IF the GitHub URL is invalid or inaccessible, THEN THE Repo_Processor SHALL return a descriptive error message to the user
4. WHEN cloning begins, THE RepoGraph_System SHALL stream progress updates to the frontend using Server-Sent Events
5. WHEN the repository exceeds 500MB in size, THE Repo_Processor SHALL reject the request and notify the user

### Requirement 2: File Structure Parsing and AST Analysis

**User Story:** As a developer, I want the system to parse code files and extract their structure, so that I can understand the codebase organization.

#### Acceptance Criteria

1. WHEN a Python file is encountered, THE AST_Parser SHALL extract all import statements, function definitions, and class structures
2. WHEN a JavaScript or React file is encountered, THE AST_Parser SHALL identify import statements and API call patterns
3. WHEN parsing completes for a file, THE RepoGraph_System SHALL store the file path, type, and content in the FileNode database table
4. WHEN the AST_Parser encounters a syntax error, THE RepoGraph_System SHALL log the error and continue processing other files
5. THE AST_Parser SHALL categorize each file as Frontend, Backend, Config, or Other based on file extension and location

### Requirement 3: Bridge Detection Between Frontend and Backend

**User Story:** As a full-stack developer, I want to see connections between my React components and Django API endpoints, so that I can understand the complete request flow.

#### Acceptance Criteria

1. WHEN analyzing React files, THE Bridge_Engine SHALL identify all API endpoint references using pattern matching for axios, fetch, and similar HTTP libraries
2. WHEN analyzing Django files, THE Bridge_Engine SHALL extract URL patterns from urls.py configuration files
3. WHEN an API endpoint string in React code matches a Django URL pattern, THE Bridge_Engine SHALL create a Dependency_Edge linking the two FileNodes
4. THE Bridge_Engine SHALL handle both absolute and relative URL paths when matching endpoints
5. WHEN bridge detection completes, THE RepoGraph_System SHALL store all identified connections in the Dependency database table

### Requirement 4: Database Schema and Data Persistence

**User Story:** As a system administrator, I want repository data stored in a structured database, so that analysis results can be retrieved efficiently.

#### Acceptance Criteria

1. THE RepoGraph_System SHALL maintain a Project table storing repository URL, name, owner, clone timestamp, and analysis status
2. THE RepoGraph_System SHALL maintain a FileNode table storing file path, file type, code content, and AI-generated summary
3. THE RepoGraph_System SHALL maintain a Dependency table with a self-referencing many-to-many relationship between FileNodes
4. WHEN a FileNode is deleted, THE RepoGraph_System SHALL cascade delete all associated Dependency records
5. THE RepoGraph_System SHALL use PostgreSQL as the database engine

### Requirement 5: Interactive Graph Visualization

**User Story:** As a developer, I want to see an interactive 2D graph of the repository structure, so that I can visually explore file relationships.

#### Acceptance Criteria

1. WHEN repository analysis completes, THE Graph_Canvas SHALL render all FileNodes as interactive nodes using React Flow
2. THE Graph_Canvas SHALL color-code nodes as Blue for React files, Green for Django files, Yellow for Config files, and Purple for Model files
3. WHEN a user clicks and drags on the canvas, THE Graph_Canvas SHALL pan the viewport
4. WHEN a user scrolls on the canvas, THE Graph_Canvas SHALL zoom in or out
5. THE Graph_Canvas SHALL render Dependency_Edges as directed arrows connecting source and target nodes

### Requirement 6: Automatic Layout Organization

**User Story:** As a developer, I want the graph to be automatically organized in a readable layout, so that I don't have to manually arrange hundreds of nodes.

#### Acceptance Criteria

1. WHEN the graph is initially loaded, THE Layout_Engine SHALL apply a hierarchical tree layout algorithm using dagre or elkjs
2. THE Layout_Engine SHALL position nodes to minimize edge crossings and overlaps
3. WHEN the layout calculation completes, THE Graph_Canvas SHALL animate nodes to their calculated positions
4. THE Layout_Engine SHALL group related files by directory structure when possible
5. WHEN a user clicks a "Re-layout" button, THE Layout_Engine SHALL recalculate and apply the layout algorithm

### Requirement 7: AI-Powered Code Analysis

**User Story:** As a developer, I want AI-generated insights about each file's purpose and complexity, so that I can quickly understand unfamiliar code.

#### Acceptance Criteria

1. WHEN a FileNode is created, THE AI_Agent SHALL send the file content to Google Gemini API for analysis
2. THE AI_Agent SHALL request structured JSON output containing purpose, logic_flow, external_calls, and complexity_score fields
3. WHEN the AI analysis completes, THE RepoGraph_System SHALL store the generated summary in the FileNode record
4. THE AI_Agent SHALL use Redis caching to avoid re-analyzing files with identical content hashes
5. WHEN the AI API returns an error, THE RepoGraph_System SHALL retry up to 3 times before marking the analysis as failed

### Requirement 8: Interactive Node Details Sidebar

**User Story:** As a developer, I want to click on a node and see detailed information, so that I can understand that file's role without leaving the visualization.

#### Acceptance Criteria

1. WHEN a user clicks a node on the Graph_Canvas, THE Interactive_Sidebar SHALL display the file path and AI-generated purpose
2. THE Interactive_Sidebar SHALL list all inward dependencies showing which files import or reference the selected file
3. THE Interactive_Sidebar SHALL list all outward dependencies showing which files the selected file imports or references
4. THE Interactive_Sidebar SHALL display a syntax-highlighted code snippet of the file content
5. WHEN a user clicks outside the sidebar or presses Escape, THE Interactive_Sidebar SHALL close

### Requirement 9: Graph Filtering and Search

**User Story:** As a developer, I want to filter and search the graph, so that I can focus on specific parts of the codebase.

#### Acceptance Criteria

1. WHEN a user toggles the "Hide node_modules" filter, THE Graph_Canvas SHALL hide all nodes with paths containing node_modules
2. WHEN a user toggles the "Hide tests" filter, THE Graph_Canvas SHALL hide all nodes with paths containing test, spec, or __tests__
3. WHEN a user toggles the "Hide stylesheets" filter, THE Graph_Canvas SHALL hide all nodes with .css, .scss, or .less extensions
4. WHEN a user enters two file names in the workflow search, THE Graph_Canvas SHALL highlight the shortest path between those nodes
5. THE RepoGraph_System SHALL display a search bar that filters visible nodes by file name as the user types

### Requirement 10: Visual Enhancements and UX Features

**User Story:** As a developer, I want visual cues and navigation aids, so that I can efficiently explore large repositories.

#### Acceptance Criteria

1. THE Graph_Canvas SHALL display a minimap in the bottom-right corner showing the full graph with current viewport indicator
2. THE Graph_Canvas SHALL provide zoom-to-fit and zoom-to-selection controls
3. WHEN heatmap overlay is enabled, THE Graph_Canvas SHALL scale node size based on file line count
4. WHERE heatmap overlay supports commit frequency, THE Graph_Canvas SHALL scale node size based on Git commit history
5. THE Graph_Canvas SHALL display edge labels showing the type of dependency when zoomed in sufficiently

### Requirement 11: File-Specific AI Chatbot

**User Story:** As a developer, I want to chat with an AI about a specific file, so that I can ask questions and understand how it's used across the codebase.

#### Acceptance Criteria

1. WHEN a user selects a file and opens the chat interface, THE Chatbot_Assistant SHALL load the file content and its dependency information into context
2. WHEN a user asks a question about the file, THE Chatbot_Assistant SHALL send the question and file context to Google Gemini API
3. THE Chatbot_Assistant SHALL provide responses explaining the file's purpose, implementation details, and usage patterns
4. WHEN asked about dependencies, THE Chatbot_Assistant SHALL explain how the file is used in other parts of the codebase
5. THE Chatbot_Assistant SHALL maintain conversation history for the duration of the session

### Requirement 12: Progress Streaming and Real-Time Updates

**User Story:** As a developer, I want to see real-time progress while the repository is being analyzed, so that I know the system is working.

#### Acceptance Criteria

1. WHEN repository processing begins, THE RepoGraph_System SHALL establish a Server-Sent Events connection to the frontend
2. THE RepoGraph_System SHALL stream status updates including "Cloning repository", "Parsing files", and "AI analyzing" messages
3. WHEN each file is processed, THE RepoGraph_System SHALL send a progress update with percentage completion
4. WHEN all processing completes, THE RepoGraph_System SHALL send a final "Complete" message and close the SSE connection
5. IF an error occurs during processing, THE RepoGraph_System SHALL send an error message through the SSE connection

### Requirement 13: Security and Resource Management

**User Story:** As a system administrator, I want the system to clean up temporary files and prevent resource exhaustion, so that the server remains stable.

#### Acceptance Criteria

1. WHEN repository analysis completes, THE Repo_Processor SHALL delete the temporary clone directory within 5 minutes
2. THE RepoGraph_System SHALL implement a background task using Celery to clean up orphaned temporary directories older than 1 hour
3. THE RepoGraph_System SHALL limit concurrent repository processing to 5 simultaneous analyses
4. WHEN a user's session ends, THE RepoGraph_System SHALL mark their temporary files for immediate cleanup
5. THE RepoGraph_System SHALL validate and sanitize all GitHub URLs to prevent command injection attacks

### Requirement 14: API Design and Backend Architecture

**User Story:** As a frontend developer, I want well-documented REST APIs, so that I can integrate the visualization interface with the backend services.

#### Acceptance Criteria

1. THE RepoGraph_System SHALL expose a POST /api/projects endpoint that accepts a GitHub URL and initiates repository processing
2. THE RepoGraph_System SHALL expose a GET /api/projects/{id}/graph endpoint that returns all FileNodes and Dependencies as JSON
3. THE RepoGraph_System SHALL expose a GET /api/files/{id} endpoint that returns detailed information for a specific FileNode
4. THE RepoGraph_System SHALL expose a POST /api/chat endpoint that accepts a file ID and user message for the Chatbot_Assistant
5. THE RepoGraph_System SHALL use Django Ninja for API implementation with automatic OpenAPI documentation generation

### Requirement 15: Caching and Performance Optimization

**User Story:** As a developer, I want fast response times when viewing previously analyzed repositories, so that I can work efficiently.

#### Acceptance Criteria

1. WHEN a repository with the same commit hash has been analyzed before, THE RepoGraph_System SHALL return cached results instead of re-processing
2. THE AI_Agent SHALL cache analysis results in Redis using file content hash as the key
3. THE RepoGraph_System SHALL cache graph layout calculations for 24 hours
4. WHEN serving the graph data, THE RepoGraph_System SHALL use database query optimization with select_related and prefetch_related
5. THE RepoGraph_System SHALL implement pagination for repositories with more than 1000 files

"""
API schemas for Django Ninja.
"""

from typing import List, Optional
from ninja import Schema
from datetime import datetime


class ProjectCreate(Schema):
    """Schema for creating a new project"""
    github_url: str


class ProjectResponse(Schema):
    """Schema for project response"""
    id: int
    github_url: str
    repo_name: str
    repo_owner: str
    status: str
    created_at: datetime
    sse_endpoint: Optional[str] = None


class ProjectStatus(Schema):
    """Schema for project status"""
    id: int
    status: str
    progress: int  # 0-100
    error_message: Optional[str] = None


class NodeData(Schema):
    """Schema for graph node data"""
    id: int
    file_path: str
    file_type: str
    line_count: int
    ai_purpose: Optional[str] = None
    ai_complexity_score: Optional[int] = None


class EdgeData(Schema):
    """Schema for graph edge data"""
    id: int
    source_id: int
    target_id: int
    dependency_type: str
    confidence: float


class GraphData(Schema):
    """Schema for complete graph data"""
    nodes: List[NodeData]
    edges: List[EdgeData]


class DependencyInfo(Schema):
    """Schema for dependency information"""
    id: int
    file_path: str
    file_type: str
    dependency_type: str


class FileDetails(Schema):
    """Schema for detailed file information"""
    id: int
    file_path: str
    file_type: str
    line_count: int
    ai_purpose: Optional[str] = None
    ai_logic_flow: Optional[str] = None
    ai_external_calls: List[str] = []
    ai_complexity_score: Optional[int] = None
    inward_dependencies: List[DependencyInfo]
    outward_dependencies: List[DependencyInfo]
    code_snippet: str


class ChatRequest(Schema):
    """Schema for chat request"""
    file_id: int
    message: str
    conversation_history: Optional[List[dict]] = []


class ChatResponse(Schema):
    """Schema for chat response"""
    message: str

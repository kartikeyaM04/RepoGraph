"""
API endpoints for RepoGraph.
"""

from typing import List
from ninja import Router
from django.shortcuts import get_object_or_404
from django.http import StreamingHttpResponse
import json
import time

from core.models import Project, FileNode, Dependency
from core.schemas import (
    ProjectCreate, ProjectResponse, ProjectStatus,
    GraphData, NodeData, EdgeData,
    FileDetails, DependencyInfo,
    ChatRequest, ChatResponse
)
from core.tasks import process_repository
from core.services.ai_agent import AIAgent, Message

router = Router()


@router.post("/projects", response=ProjectResponse)
def create_project(request, payload: ProjectCreate):
    """
    Initiate repository analysis.
    Returns project ID and SSE endpoint.
    """
    # Create project
    project = Project.objects.create(
        github_url=payload.github_url,
        repo_name='',
        repo_owner='',
        commit_hash='',
        status='pending'
    )
    
    # Trigger background task
    process_repository.delay(project.id)
    
    return ProjectResponse(
        id=project.id,
        github_url=project.github_url,
        repo_name=project.repo_name or 'Processing...',
        repo_owner=project.repo_owner or 'Processing...',
        status=project.status,
        created_at=project.created_at,
        sse_endpoint=f"/api/projects/{project.id}/progress"
    )


@router.get("/projects/{project_id}/status", response=ProjectStatus)
def get_project_status(request, project_id: int):
    """Get current processing status"""
    project = get_object_or_404(Project, id=project_id)
    
    # Calculate progress percentage
    progress_map = {
        'pending': 0,
        'cloning': 20,
        'parsing': 40,
        'analyzing': 70,
        'complete': 100,
        'failed': 0,
    }
    
    return ProjectStatus(
        id=project.id,
        status=project.status,
        progress=progress_map.get(project.status, 0),
        error_message=project.error_message
    )


@router.get("/projects/{project_id}/graph", response=GraphData)
def get_graph_data(request, project_id: int):
    """
    Return all nodes and edges for visualization.
    Includes file metadata and dependencies.
    """
    project = get_object_or_404(Project, id=project_id)
    
    # Get all file nodes with optimized query
    file_nodes = FileNode.objects.filter(project=project).select_related('project')
    
    # Build nodes list
    nodes = []
    for file_node in file_nodes:
        nodes.append(NodeData(
            id=file_node.id,
            file_path=file_node.file_path,
            file_type=file_node.file_type,
            line_count=file_node.line_count,
            ai_purpose=file_node.ai_purpose,
            ai_complexity_score=file_node.ai_complexity_score
        ))
    
    # Get all dependencies with optimized query
    dependencies = Dependency.objects.filter(
        project=project
    ).select_related('source_file', 'target_file')
    
    # Build edges list
    edges = []
    for dep in dependencies:
        edges.append(EdgeData(
            id=dep.id,
            source_id=dep.source_file.id,
            target_id=dep.target_file.id,
            dependency_type=dep.dependency_type,
            confidence=dep.confidence
        ))
    
    return GraphData(nodes=nodes, edges=edges)


@router.get("/files/{file_id}", response=FileDetails)
def get_file_details(request, file_id: int):
    """Get detailed information for specific file"""
    file_node = get_object_or_404(FileNode, id=file_id)
    
    # Get inward dependencies
    inward_deps = []
    for dep in file_node.inward_dependencies.select_related('source_file'):
        inward_deps.append(DependencyInfo(
            id=dep.source_file.id,
            file_path=dep.source_file.file_path,
            file_type=dep.source_file.file_type,
            dependency_type=dep.dependency_type
        ))
    
    # Get outward dependencies
    outward_deps = []
    for dep in file_node.outward_dependencies.select_related('target_file'):
        outward_deps.append(DependencyInfo(
            id=dep.target_file.id,
            file_path=dep.target_file.file_path,
            file_type=dep.target_file.file_type,
            dependency_type=dep.dependency_type
        ))
    
    # Get code snippet (first 50 lines)
    lines = file_node.content.splitlines()
    code_snippet = '\n'.join(lines[:50])
    
    return FileDetails(
        id=file_node.id,
        file_path=file_node.file_path,
        file_type=file_node.file_type,
        line_count=file_node.line_count,
        ai_purpose=file_node.ai_purpose,
        ai_logic_flow=file_node.ai_logic_flow,
        ai_external_calls=file_node.ai_external_calls or [],
        ai_complexity_score=file_node.ai_complexity_score,
        inward_dependencies=inward_deps,
        outward_dependencies=outward_deps,
        code_snippet=code_snippet
    )


@router.post("/chat", response=ChatResponse)
def chat(request, payload: ChatRequest):
    """
    Send message to AI chatbot about specific file.
    Returns AI-generated response.
    """
    file_node = get_object_or_404(FileNode, id=payload.file_id)
    
    # Get dependencies
    dependencies = []
    for dep in file_node.outward_dependencies.select_related('target_file'):
        dependencies.append({
            'type': dep.dependency_type,
            'path': dep.target_file.file_path
        })
    
    # Convert conversation history
    conversation_history = []
    for msg in payload.conversation_history or []:
        conversation_history.append(Message(
            role=msg.get('role', 'user'),
            content=msg.get('content', '')
        ))
    
    # Generate response
    ai_agent = AIAgent()
    response = ai_agent.generate_chat_response(
        file_content=file_node.content,
        file_path=file_node.file_path,
        dependencies=dependencies,
        user_message=payload.message,
        conversation_history=conversation_history
    )
    
    return ChatResponse(message=response)


def progress_stream_generator(project_id: int):
    """Generator for SSE progress updates"""
    try:
        project = Project.objects.get(id=project_id)
        last_status = None
        
        while True:
            project.refresh_from_db()
            
            if project.status != last_status:
                last_status = project.status
                
                # Send status update
                data = {
                    'status': project.status,
                    'message': f'Status: {project.status}',
                }
                
                yield f"data: {json.dumps(data)}\n\n"
                
                # If complete or failed, close connection
                if project.status in ['complete', 'failed']:
                    if project.status == 'failed':
                        yield f"data: {json.dumps({'error': project.error_message})}\n\n"
                    break
            
            time.sleep(1)
    
    except Project.DoesNotExist:
        yield f"data: {json.dumps({'error': 'Project not found'})}\n\n"


@router.get("/projects/{project_id}/progress")
def project_progress_stream(request, project_id: int):
    """
    Server-Sent Events endpoint for real-time progress.
    Streams: cloning, parsing, analyzing, complete.
    """
    response = StreamingHttpResponse(
        progress_stream_generator(project_id),
        content_type='text/event-stream'
    )
    response['Cache-Control'] = 'no-cache'
    response['X-Accel-Buffering'] = 'no'
    return response

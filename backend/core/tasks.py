"""
Celery tasks for background processing.
"""

import os
import hashlib
from pathlib import Path
from celery import shared_task
from django.utils import timezone
from django.conf import settings

from core.models import Project, FileNode, Dependency
from core.services.repo_processor import RepoProcessor, InvalidURLError, CloneError
from core.services.ast_parser import ASTParser
from core.services.bridge_engine import BridgeEngine
from core.services.ai_agent import AIAgent


@shared_task(bind=True)
def process_repository(self, project_id: int):
    """
    Process repository: clone → parse → analyze → cleanup.
    
    Args:
        project_id: ID of Project to process
    """
    try:
        # Get project
        project = Project.objects.get(id=project_id)
        
        # Initialize services
        repo_processor = RepoProcessor()
        ast_parser = ASTParser()
        bridge_engine = BridgeEngine()
        ai_agent = AIAgent()
        
        # Update status: Cloning
        project.status = 'cloning'
        project.save()
        
        # Clone repository
        try:
            repo_path = repo_processor.clone_repository(project.github_url, project_id)
        except (InvalidURLError, CloneError) as e:
            project.status = 'failed'
            project.error_message = str(e)
            project.save()
            return
        
        # Extract metadata
        metadata = repo_processor.get_repo_metadata(repo_path)
        project.repo_name = metadata['repo_name']
        project.repo_owner = metadata['repo_owner']
        project.branch = metadata['branch']
        project.commit_hash = metadata['commit_hash']
        project.save()
        
        # Update status: Parsing
        project.status = 'parsing'
        project.save()
        
        # Parse files
        file_nodes = []
        api_calls = []
        
        for file_path in repo_path.rglob('*'):
            if file_path.is_file():
                # Skip binary files and large files
                try:
                    if file_path.stat().st_size > 1024 * 1024:  # Skip files > 1MB
                        continue
                    
                    # Skip common directories
                    path_str = str(file_path)
                    if any(skip in path_str for skip in ['.git', 'node_modules', '__pycache__', '.venv', 'venv']):
                        continue
                    
                    # Read file content
                    try:
                        content = file_path.read_text(encoding='utf-8')
                    except (UnicodeDecodeError, PermissionError):
                        continue
                    
                    # Calculate content hash
                    content_hash = hashlib.sha256(content.encode()).hexdigest()
                    
                    # Categorize file
                    relative_path = file_path.relative_to(repo_path)
                    file_type = ast_parser.categorize_file(relative_path)
                    
                    # Parse file
                    parse_result = ast_parser.parse_file(file_path, content)
                    
                    # Create FileNode
                    file_node = FileNode.objects.create(
                        project=project,
                        file_path=str(relative_path),
                        file_type=file_type,
                        content=content,
                        content_hash=content_hash,
                        line_count=parse_result.line_count
                    )
                    
                    file_nodes.append({
                        'id': file_node.id,
                        'path': str(relative_path),
                        'type': file_type,
                        'content': content,
                        'imports': parse_result.imports,
                    })
                    
                    # Collect API calls
                    for api_call in parse_result.api_calls:
                        api_calls.append({
                            'file_id': file_node.id,
                            'url': api_call.url,
                            'method': api_call.method,
                        })
                    
                except Exception:
                    continue
        
        # Create dependencies from imports
        for file_data in file_nodes:
            source_file = FileNode.objects.get(id=file_data['id'])
            
            for import_path in file_data['imports']:
                # Try to find matching file
                for target_data in file_nodes:
                    target_path = target_data['path']
                    
                    # Simple matching logic
                    if import_path in target_path or target_path.replace('/', '.').replace('.py', '') in import_path:
                        target_file = FileNode.objects.get(id=target_data['id'])
                        
                        # Create dependency
                        Dependency.objects.get_or_create(
                            project=project,
                            source_file=source_file,
                            target_file=target_file,
                            dependency_type='import',
                            defaults={'confidence': 0.8}
                        )
                        break
        
        # Find bridges between frontend and backend
        frontend_files = [f for f in file_nodes if f['type'] == 'frontend']
        backend_files = [f for f in file_nodes if f['type'] == 'backend']
        
        bridges = bridge_engine.find_bridges(frontend_files, backend_files, api_calls)
        
        for bridge in bridges:
            try:
                source_file = FileNode.objects.get(id=bridge.frontend_file_id)
                target_file = FileNode.objects.get(id=bridge.backend_file_id)
                
                Dependency.objects.get_or_create(
                    project=project,
                    source_file=source_file,
                    target_file=target_file,
                    dependency_type='bridge',
                    defaults={'confidence': bridge.confidence}
                )
            except FileNode.DoesNotExist:
                continue
        
        # Update status: Analyzing
        project.status = 'analyzing'
        project.save()
        
        # AI analysis of files
        for file_node in FileNode.objects.filter(project=project):
            # Skip very large files
            if len(file_node.content) > 10000:
                continue
            
            analysis = ai_agent.analyze_file(file_node.content, file_node.file_path)
            
            if analysis:
                file_node.ai_purpose = analysis.purpose
                file_node.ai_logic_flow = analysis.logic_flow
                file_node.ai_external_calls = analysis.external_calls
                file_node.ai_complexity_score = analysis.complexity_score
                file_node.ai_analyzed_at = timezone.now()
                file_node.save()
        
        # Cleanup
        repo_processor.cleanup_temp_directory(repo_path)
        
        # Update status: Complete
        project.status = 'complete'
        project.completed_at = timezone.now()
        project.save()
        
    except Project.DoesNotExist:
        pass
    except Exception as e:
        try:
            project = Project.objects.get(id=project_id)
            project.status = 'failed'
            project.error_message = f"Unexpected error: {str(e)}"
            project.save()
        except:
            pass


@shared_task
def cleanup_temp_directories():
    """
    Scheduled task to clean up orphaned temporary directories.
    Runs every hour.
    """
    import time
    import shutil
    
    temp_dir = Path(settings.TEMP_REPO_DIR)
    
    if not temp_dir.exists():
        return
    
    current_time = time.time()
    one_hour_ago = current_time - 3600
    five_minutes_ago = current_time - 300
    
    for project_dir in temp_dir.iterdir():
        if not project_dir.is_dir():
            continue
        
        try:
            # Get directory age
            dir_age = project_dir.stat().st_mtime
            
            # Check if project exists
            project_id = int(project_dir.name)
            try:
                project = Project.objects.get(id=project_id)
                
                # Delete if completed/failed and older than 5 minutes
                if project.status in ['complete', 'failed'] and dir_age < five_minutes_ago:
                    shutil.rmtree(project_dir)
                
            except Project.DoesNotExist:
                # Delete orphaned directories older than 1 hour
                if dir_age < one_hour_ago:
                    shutil.rmtree(project_dir)
        
        except (ValueError, PermissionError):
            continue

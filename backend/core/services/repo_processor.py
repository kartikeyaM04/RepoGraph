"""
Repository processing service for cloning and managing GitHub repositories.
"""

import os
import re
import shutil
from pathlib import Path
from typing import Dict, Optional
from git import Repo, GitCommandError
from django.conf import settings


class InvalidURLError(Exception):
    """Raised when GitHub URL is invalid"""
    pass


class CloneError(Exception):
    """Raised when repository cloning fails"""
    pass


class RepoProcessor:
    """Service for cloning and managing GitHub repositories"""
    
    # GitHub URL pattern
    GITHUB_URL_PATTERN = re.compile(
        r'^https://github\.com/[\w-]+/[\w.-]+/?$'
    )
    
    # Maximum repository size in bytes (500MB)
    MAX_REPO_SIZE = 500 * 1024 * 1024
    
    def validate_url(self, github_url: str) -> bool:
        """
        Validate GitHub URL format and sanitize for security.
        
        Args:
            github_url: GitHub repository URL
            
        Returns:
            True if valid
            
        Raises:
            InvalidURLError: If URL is invalid or potentially malicious
        """
        if not github_url:
            raise InvalidURLError("URL cannot be empty")
        
        # Remove trailing slashes and whitespace
        github_url = github_url.strip().rstrip('/')
        
        # Check for command injection attempts
        dangerous_chars = [';', '&', '|', '`', '$', '(', ')', '<', '>']
        if any(char in github_url for char in dangerous_chars):
            raise InvalidURLError("URL contains invalid characters")
        
        # Validate against GitHub URL pattern
        if not self.GITHUB_URL_PATTERN.match(github_url):
            raise InvalidURLError(
                "Invalid GitHub URL format. Expected: https://github.com/owner/repo"
            )
        
        return True
    
    def clone_repository(self, github_url: str, project_id: int) -> Path:
        """
        Clone GitHub repository to temporary directory.
        
        Args:
            github_url: GitHub repository URL
            project_id: Project ID for directory naming
            
        Returns:
            Path to cloned repository
            
        Raises:
            InvalidURLError: If URL is invalid
            CloneError: If cloning fails
        """
        # Validate URL first
        self.validate_url(github_url)
        
        # Create temporary directory path
        temp_dir = Path(settings.TEMP_REPO_DIR) / str(project_id)
        
        # Remove existing directory if it exists
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
        
        # Create directory
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Clone repository
            repo = Repo.clone_from(
                github_url,
                temp_dir,
                depth=1  # Shallow clone for speed
            )
            
            # Check repository size
            repo_size = sum(
                f.stat().st_size 
                for f in temp_dir.rglob('*') 
                if f.is_file()
            )
            
            if repo_size > self.MAX_REPO_SIZE:
                # Clean up and raise error
                shutil.rmtree(temp_dir)
                raise CloneError(
                    f"Repository size ({repo_size / 1024 / 1024:.2f}MB) "
                    f"exceeds maximum allowed size (500MB)"
                )
            
            return temp_dir
            
        except GitCommandError as e:
            # Clean up on failure
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
            
            if "not found" in str(e).lower() or "404" in str(e):
                raise CloneError("Repository not found or inaccessible")
            elif "authentication" in str(e).lower():
                raise CloneError("Repository requires authentication")
            else:
                raise CloneError(f"Failed to clone repository: {str(e)}")
        
        except Exception as e:
            # Clean up on failure
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
            raise CloneError(f"Unexpected error during cloning: {str(e)}")
    
    def get_repo_metadata(self, repo_path: Path) -> Dict[str, str]:
        """
        Extract repository metadata from cloned repository.
        
        Args:
            repo_path: Path to cloned repository
            
        Returns:
            Dictionary with repo_name, repo_owner, branch, commit_hash
        """
        try:
            repo = Repo(repo_path)
            
            # Get remote URL
            remote_url = repo.remotes.origin.url
            
            # Extract owner and name from URL
            # Format: https://github.com/owner/repo.git or https://github.com/owner/repo
            match = re.search(r'github\.com[:/]([\w-]+)/([\w.-]+?)(?:\.git)?$', remote_url)
            if match:
                repo_owner = match.group(1)
                repo_name = match.group(2)
            else:
                repo_owner = "unknown"
                repo_name = "unknown"
            
            # Get current branch
            try:
                branch = repo.active_branch.name
            except:
                branch = "main"
            
            # Get commit hash
            commit_hash = repo.head.commit.hexsha
            
            return {
                'repo_name': repo_name,
                'repo_owner': repo_owner,
                'branch': branch,
                'commit_hash': commit_hash,
            }
            
        except Exception as e:
            return {
                'repo_name': 'unknown',
                'repo_owner': 'unknown',
                'branch': 'main',
                'commit_hash': '',
            }
    
    def cleanup_temp_directory(self, repo_path: Path) -> None:
        """
        Delete temporary clone directory.
        
        Args:
            repo_path: Path to repository directory
        """
        try:
            if repo_path.exists():
                shutil.rmtree(repo_path)
        except PermissionError:
            # Log error but don't raise - cleanup will be handled by scheduled task
            pass
        except Exception:
            # Log error but don't raise
            pass

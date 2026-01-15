"""
Core models for RepoGraph application.
"""

from django.db import models


class Project(models.Model):
    """Repository project"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('cloning', 'Cloning'),
        ('parsing', 'Parsing'),
        ('analyzing', 'Analyzing'),
        ('complete', 'Complete'),
        ('failed', 'Failed'),
    ]
    
    github_url = models.URLField(unique=True)
    repo_name = models.CharField(max_length=255)
    repo_owner = models.CharField(max_length=255)
    branch = models.CharField(max_length=255, default='main')
    commit_hash = models.CharField(max_length=40)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.repo_owner}/{self.repo_name}"


class FileNode(models.Model):
    """Individual file in repository"""
    
    FILE_TYPE_CHOICES = [
        ('frontend', 'Frontend'),
        ('backend', 'Backend'),
        ('config', 'Config'),
        ('model', 'Model'),
        ('other', 'Other'),
    ]
    
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='files'
    )
    file_path = models.CharField(max_length=512)
    file_type = models.CharField(
        max_length=20,
        choices=FILE_TYPE_CHOICES,
        default='other'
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
    
    def __str__(self):
        return f"{self.project.repo_name}/{self.file_path}"


class Dependency(models.Model):
    """Relationship between files"""
    
    DEPENDENCY_TYPE_CHOICES = [
        ('import', 'Import'),
        ('api_call', 'API Call'),
        ('bridge', 'Bridge'),
    ]
    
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
        choices=DEPENDENCY_TYPE_CHOICES,
        default='import'
    )
    line_number = models.IntegerField(null=True, blank=True)
    confidence = models.FloatField(default=1.0)  # 0.0 to 1.0
    
    class Meta:
        unique_together = ('source_file', 'target_file', 'dependency_type')
        indexes = [
            models.Index(fields=['project', 'dependency_type']),
        ]
    
    def __str__(self):
        return f"{self.source_file.file_path} -> {self.target_file.file_path} ({self.dependency_type})"

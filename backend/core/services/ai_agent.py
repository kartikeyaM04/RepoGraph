"""
AI Agent service for analyzing code files using Google Gemini API.
"""

import json
import hashlib
import time
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
import redis
from django.conf import settings
import google.generativeai as genai


@dataclass
class FileAnalysis:
    """AI-generated analysis of a code file"""
    purpose: str  # 3-sentence summary
    logic_flow: str  # High-level flow description
    external_calls: List[str]  # APIs, libraries used
    complexity_score: int  # 1-10 scale


@dataclass
class Message:
    """Chat message"""
    role: str  # 'user' or 'assistant'
    content: str


class AIAgent:
    """Service for AI-powered code analysis using Google Gemini"""
    
    # Cache TTL: 7 days
    CACHE_TTL = 7 * 24 * 60 * 60
    
    # Layout cache TTL: 24 hours
    LAYOUT_CACHE_TTL = 24 * 60 * 60
    
    # Retry configuration
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds
    
    def __init__(self):
        """Initialize AI Agent with Redis and Gemini API"""
        # Set up Redis connection
        self.redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            decode_responses=True
        )
        
        # Configure Gemini API
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-pro')
        else:
            self.model = None
    
    def _generate_cache_key(self, content: str) -> str:
        """
        Generate cache key using SHA256 hash of content.
        
        Args:
            content: File content
            
        Returns:
            Cache key string
        """
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        return f"ai_analysis:{content_hash}"
    
    def _generate_layout_cache_key(self, project_id: int, commit_hash: str) -> str:
        """
        Generate cache key for graph layout.
        
        Args:
            project_id: Project ID
            commit_hash: Git commit hash
            
        Returns:
            Cache key string
        """
        return f"graph_layout:{project_id}:{commit_hash}"
    
    def get_cached_layout(self, project_id: int, commit_hash: str) -> Optional[Dict]:
        """
        Retrieve cached graph layout.
        
        Args:
            project_id: Project ID
            commit_hash: Git commit hash
            
        Returns:
            Cached layout data or None
        """
        try:
            cache_key = self._generate_layout_cache_key(project_id, commit_hash)
            cached_data = self.redis_client.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
        except Exception:
            pass
        return None
    
    def cache_layout(self, project_id: int, commit_hash: str, layout_data: Dict) -> None:
        """
        Cache graph layout.
        
        Args:
            project_id: Project ID
            commit_hash: Git commit hash
            layout_data: Layout positions data
        """
        try:
            cache_key = self._generate_layout_cache_key(project_id, commit_hash)
            self.redis_client.setex(
                cache_key,
                self.LAYOUT_CACHE_TTL,
                json.dumps(layout_data)
            )
        except Exception:
            pass
    
    def _get_from_cache(self, cache_key: str) -> Optional[FileAnalysis]:
        """
        Retrieve analysis from Redis cache.
        
        Args:
            cache_key: Cache key
            
        Returns:
            FileAnalysis if found, None otherwise
        """
        try:
            cached_data = self.redis_client.get(cache_key)
            if cached_data:
                data = json.loads(cached_data)
                return FileAnalysis(**data)
        except Exception:
            pass
        return None
    
    def _save_to_cache(self, cache_key: str, analysis: FileAnalysis) -> None:
        """
        Save analysis to Redis cache.
        
        Args:
            cache_key: Cache key
            analysis: FileAnalysis object
        """
        try:
            data = asdict(analysis)
            self.redis_client.setex(
                cache_key,
                self.CACHE_TTL,
                json.dumps(data)
            )
        except Exception:
            pass
    
    def analyze_file(self, file_content: str, file_path: str) -> Optional[FileAnalysis]:
        """
        Analyze file using Gemini API with caching.
        
        Args:
            file_content: Content of the file
            file_path: Path to the file
            
        Returns:
            FileAnalysis object or None if analysis fails
        """
        # Check cache first
        cache_key = self._generate_cache_key(file_content)
        cached_analysis = self._get_from_cache(cache_key)
        if cached_analysis:
            return cached_analysis
        
        # If no API key configured, return None
        if not self.model:
            return None
        
        # Prepare prompt
        file_type = file_path.split('.')[-1] if '.' in file_path else 'unknown'
        
        prompt = f"""Analyze this {file_type} file from path {file_path}.

Return JSON with:
- purpose: 3-sentence summary of what this file does
- logic_flow: High-level description of the logic flow
- external_calls: List of external APIs, libraries, or services used
- complexity_score: Rate complexity from 1 (simple) to 10 (very complex)

File content:
{file_content[:5000]}  # Limit to first 5000 chars

Return ONLY valid JSON, no other text."""
        
        # Retry logic with exponential backoff
        for attempt in range(self.MAX_RETRIES):
            try:
                response = self.model.generate_content(prompt)
                
                # Parse JSON response
                response_text = response.text.strip()
                
                # Remove markdown code blocks if present
                if response_text.startswith('```'):
                    response_text = response_text.split('```')[1]
                    if response_text.startswith('json'):
                        response_text = response_text[4:]
                    response_text = response_text.strip()
                
                data = json.loads(response_text)
                
                # Create FileAnalysis object
                analysis = FileAnalysis(
                    purpose=data.get('purpose', 'No analysis available'),
                    logic_flow=data.get('logic_flow', 'No analysis available'),
                    external_calls=data.get('external_calls', []),
                    complexity_score=min(max(data.get('complexity_score', 5), 1), 10)
                )
                
                # Cache the result
                self._save_to_cache(cache_key, analysis)
                
                return analysis
                
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract information
                if attempt == self.MAX_RETRIES - 1:
                    return FileAnalysis(
                        purpose="Analysis failed: Invalid JSON response",
                        logic_flow="",
                        external_calls=[],
                        complexity_score=5
                    )
            
            except Exception as e:
                if attempt == self.MAX_RETRIES - 1:
                    return None
                
                # Exponential backoff
                time.sleep(self.RETRY_DELAY * (2 ** attempt))
        
        return None
    
    def generate_chat_response(
        self,
        file_content: str,
        file_path: str,
        dependencies: List[Dict],
        user_message: str,
        conversation_history: List[Message] = None
    ) -> str:
        """
        Generate chatbot response about specific file.
        
        Args:
            file_content: Content of the file
            file_path: Path to the file
            dependencies: List of file dependencies
            user_message: User's question
            conversation_history: Previous messages in conversation
            
        Returns:
            AI-generated response
        """
        if not self.model:
            return "AI service is not configured. Please set GEMINI_API_KEY."
        
        # Build context
        context = f"""You are a helpful code assistant. You are analyzing the file: {file_path}

File content:
{file_content[:3000]}

Dependencies:
"""
        
        for dep in dependencies[:10]:  # Limit to 10 dependencies
            context += f"- {dep.get('type', 'unknown')}: {dep.get('path', 'unknown')}\n"
        
        # Build conversation
        conversation = context + "\n\nConversation:\n"
        
        if conversation_history:
            for msg in conversation_history[-5:]:  # Last 5 messages
                conversation += f"{msg.role}: {msg.content}\n"
        
        conversation += f"user: {user_message}\nassistant: "
        
        try:
            response = self.model.generate_content(conversation)
            return response.text
        except Exception as e:
            return f"Error generating response: {str(e)}"

"""
Bridge Engine service for identifying connections between frontend and backend.
"""

import re
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class URLPattern:
    """Represents a Django URL pattern"""
    pattern: str
    regex_pattern: str
    view_name: str
    file_path: str


@dataclass
class BridgeConnection:
    """Represents a connection between frontend and backend"""
    frontend_file_id: int
    backend_file_id: int
    api_endpoint: str
    confidence: float  # 0.0 to 1.0


class BridgeEngine:
    """Service for finding connections between React frontend and Django backend"""
    
    def extract_django_urls(self, content: str, file_path: str) -> List[URLPattern]:
        """
        Parse Django urls.py file to extract URL patterns.
        
        Args:
            content: Content of urls.py file
            file_path: Path to urls.py file
            
        Returns:
            List of URLPattern objects
        """
        patterns = []
        
        # Pattern for path() function
        # path('api/users/', views.user_list, name='user-list')
        path_pattern = r"path\s*\(\s*['\"]([^'\"]+)['\"]\s*,\s*([^,]+)"
        
        matches = re.finditer(path_pattern, content)
        for match in matches:
            url_path = match.group(1)
            view_name = match.group(2).strip()
            
            # Convert Django path to regex
            # Replace <type:name> with regex patterns
            regex_pattern = url_path
            regex_pattern = re.sub(r'<int:\w+>', r'\\d+', regex_pattern)
            regex_pattern = re.sub(r'<str:\w+>', r'[^/]+', regex_pattern)
            regex_pattern = re.sub(r'<slug:\w+>', r'[\\w-]+', regex_pattern)
            regex_pattern = re.sub(r'<uuid:\w+>', r'[0-9a-f-]+', regex_pattern)
            regex_pattern = re.sub(r'<path:\w+>', r'.+', regex_pattern)
            regex_pattern = f'^{regex_pattern}$'
            
            patterns.append(URLPattern(
                pattern=url_path,
                regex_pattern=regex_pattern,
                view_name=view_name,
                file_path=file_path
            ))
        
        # Pattern for re_path() function
        # re_path(r'^api/users/(?P<id>\d+)/$', views.user_detail)
        re_path_pattern = r"re_path\s*\(\s*r?['\"]([^'\"]+)['\"]\s*,\s*([^,]+)"
        
        matches = re.finditer(re_path_pattern, content)
        for match in matches:
            regex_pattern = match.group(1)
            view_name = match.group(2).strip()
            
            patterns.append(URLPattern(
                pattern=regex_pattern,
                regex_pattern=regex_pattern,
                view_name=view_name,
                file_path=file_path
            ))
        
        return patterns
    
    def match_url_pattern(self, api_call: str, pattern: URLPattern) -> tuple[bool, float]:
        """
        Check if API call matches Django URL pattern.
        
        Args:
            api_call: API endpoint string from frontend
            pattern: Django URL pattern
            
        Returns:
            Tuple of (matches, confidence_score)
        """
        # Normalize API call (remove leading/trailing slashes)
        api_call = api_call.strip('/')
        
        # Handle absolute URLs
        if api_call.startswith('http://') or api_call.startswith('https://'):
            # Extract path from URL
            match = re.search(r'https?://[^/]+/(.+)', api_call)
            if match:
                api_call = match.group(1).strip('/')
            else:
                return False, 0.0
        
        # Normalize pattern
        pattern_str = pattern.pattern.strip('/')
        
        # Try exact match first (highest confidence)
        if api_call == pattern_str:
            return True, 1.0
        
        # Try regex match
        try:
            if re.match(pattern.regex_pattern, api_call):
                return True, 0.9
        except re.error:
            pass
        
        # Try partial match (lower confidence)
        if pattern_str in api_call or api_call in pattern_str:
            return True, 0.6
        
        # Try matching with /api/ prefix
        if api_call.startswith('api/'):
            api_call_without_prefix = api_call[4:]
            if api_call_without_prefix == pattern_str:
                return True, 0.95
            
            try:
                if re.match(pattern.regex_pattern, api_call_without_prefix):
                    return True, 0.85
            except re.error:
                pass
        
        return False, 0.0
    
    def find_bridges(
        self,
        frontend_files: List[Dict],
        backend_files: List[Dict],
        api_calls: List[Dict]
    ) -> List[BridgeConnection]:
        """
        Match API calls in frontend to Django URL patterns in backend.
        
        Args:
            frontend_files: List of frontend file dictionaries with id and path
            backend_files: List of backend file dictionaries with id, path, and content
            api_calls: List of API call dictionaries with file_id, url, method
            
        Returns:
            List of BridgeConnection objects
        """
        bridges = []
        
        # Extract URL patterns from all Django urls.py files
        url_patterns = []
        for backend_file in backend_files:
            if 'urls.py' in backend_file.get('path', ''):
                patterns = self.extract_django_urls(
                    backend_file.get('content', ''),
                    backend_file.get('path', '')
                )
                for pattern in patterns:
                    pattern.file_path = backend_file.get('path', '')
                    url_patterns.append((backend_file['id'], pattern))
        
        # Match API calls against URL patterns
        for api_call in api_calls:
            frontend_file_id = api_call['file_id']
            api_url = api_call['url']
            
            best_match = None
            best_confidence = 0.0
            
            for backend_file_id, pattern in url_patterns:
                matches, confidence = self.match_url_pattern(api_url, pattern)
                
                if matches and confidence > best_confidence:
                    best_match = backend_file_id
                    best_confidence = confidence
            
            if best_match and best_confidence >= 0.6:
                bridges.append(BridgeConnection(
                    frontend_file_id=frontend_file_id,
                    backend_file_id=best_match,
                    api_endpoint=api_url,
                    confidence=best_confidence
                ))
        
        return bridges

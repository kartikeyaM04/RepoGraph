"""
AST Parser service for extracting code structure and dependencies.
"""

import ast
import re
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, field


@dataclass
class APICall:
    """Represents an API call found in code"""
    method: str  # GET, POST, etc.
    url: str
    line_number: int


@dataclass
class ParseResult:
    """Result of parsing a file"""
    imports: List[str] = field(default_factory=list)
    function_definitions: List[str] = field(default_factory=list)
    class_definitions: List[str] = field(default_factory=list)
    api_calls: List[APICall] = field(default_factory=list)
    line_count: int = 0


class ASTParser:
    """Service for parsing source files and extracting structure"""
    
    # File type categorization rules
    FRONTEND_EXTENSIONS = {'.jsx', '.tsx', '.js', '.ts', '.vue', '.svelte'}
    FRONTEND_DIRS = {'src', 'components', 'pages', 'views', 'app', 'client'}
    
    BACKEND_EXTENSIONS = {'.py'}
    BACKEND_DIRS = {'api', 'server', 'backend', 'views', 'models', 'controllers'}
    
    CONFIG_EXTENSIONS = {'.json', '.yaml', '.yml', '.toml', '.env', '.ini', '.conf', '.config'}
    CONFIG_FILES = {'package.json', 'tsconfig.json', 'webpack.config.js', 'vite.config.js',
                   'settings.py', 'config.py', 'urls.py', '.env', 'requirements.txt'}
    
    MODEL_DIRS = {'models', 'schemas', 'entities'}
    MODEL_FILES = {'models.py', 'schema.py', 'entities.py'}
    
    def categorize_file(self, file_path: Path) -> str:
        """
        Determine file type based on extension and path patterns.
        
        Args:
            file_path: Path to file
            
        Returns:
            File type: 'frontend', 'backend', 'config', 'model', or 'other'
        """
        file_path_str = str(file_path).lower()
        file_name = file_path.name.lower()
        extension = file_path.suffix.lower()
        
        # Check for config files first (highest priority)
        if extension in self.CONFIG_EXTENSIONS or file_name in self.CONFIG_FILES:
            return 'config'
        
        # Check for model files
        if file_name in self.MODEL_FILES or any(model_dir in file_path_str for model_dir in self.MODEL_DIRS):
            return 'model'
        
        # Check for frontend files
        if extension in self.FRONTEND_EXTENSIONS:
            # If in backend directory, classify as backend
            if any(backend_dir in file_path_str for backend_dir in self.BACKEND_DIRS):
                return 'backend'
            return 'frontend'
        
        # Check for backend files
        if extension in self.BACKEND_EXTENSIONS:
            return 'backend'
        
        # Check directory patterns
        if any(frontend_dir in file_path_str for frontend_dir in self.FRONTEND_DIRS):
            return 'frontend'
        
        if any(backend_dir in file_path_str for backend_dir in self.BACKEND_DIRS):
            return 'backend'
        
        return 'other'
    
    def parse_python(self, content: str) -> ParseResult:
        """
        Parse Python file using ast module.
        
        Args:
            content: Python source code
            
        Returns:
            ParseResult with extracted information
        """
        result = ParseResult()
        result.line_count = len(content.splitlines())
        
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                # Extract imports
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        result.imports.append(alias.name)
                
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        result.imports.append(node.module)
                
                # Extract function definitions
                elif isinstance(node, ast.FunctionDef):
                    result.function_definitions.append(node.name)
                
                # Extract class definitions
                elif isinstance(node, ast.ClassDef):
                    result.class_definitions.append(node.name)
        
        except SyntaxError:
            # Log error but return partial results
            pass
        
        return result
    
    def parse_javascript(self, content: str) -> ParseResult:
        """
        Parse JavaScript/React file using regex patterns.
        
        Args:
            content: JavaScript/TypeScript source code
            
        Returns:
            ParseResult with extracted information
        """
        result = ParseResult()
        result.line_count = len(content.splitlines())
        
        # Extract import statements
        import_patterns = [
            r'import\s+.*?\s+from\s+[\'"]([^\'"]+)[\'"]',  # import X from 'module'
            r'import\s+[\'"]([^\'"]+)[\'"]',  # import 'module'
            r'require\([\'"]([^\'"]+)[\'"]\)',  # require('module')
        ]
        
        for pattern in import_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                result.imports.append(match.group(1))
        
        # Extract API calls
        api_patterns = [
            (r'axios\.(get|post|put|delete|patch)\s*\(\s*[\'"]([^\'"]+)[\'"]', 'axios'),
            (r'fetch\s*\(\s*[\'"]([^\'"]+)[\'"]', 'fetch'),
            (r'\.(get|post|put|delete|patch)\s*\(\s*[\'"]([^\'"]+)[\'"]', 'http'),
        ]
        
        for pattern, call_type in api_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                if call_type == 'axios' or call_type == 'http':
                    method = match.group(1).upper()
                    url = match.group(2)
                else:  # fetch
                    method = 'GET'  # Default for fetch
                    url = match.group(1)
                
                # Find line number
                line_number = content[:match.start()].count('\n') + 1
                
                result.api_calls.append(APICall(
                    method=method,
                    url=url,
                    line_number=line_number
                ))
        
        # Extract function definitions (basic pattern)
        function_patterns = [
            r'function\s+(\w+)\s*\(',  # function name()
            r'const\s+(\w+)\s*=\s*\([^)]*\)\s*=>',  # const name = () =>
            r'(\w+)\s*:\s*\([^)]*\)\s*=>',  # name: () =>
        ]
        
        for pattern in function_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                result.function_definitions.append(match.group(1))
        
        return result
    
    def parse_file(self, file_path: Path, content: str) -> ParseResult:
        """
        Parse file and extract structure based on file type.
        
        Args:
            file_path: Path to file
            content: File content
            
        Returns:
            ParseResult with extracted information
        """
        extension = file_path.suffix.lower()
        
        # Python files
        if extension == '.py':
            return self.parse_python(content)
        
        # JavaScript/TypeScript files
        elif extension in {'.js', '.jsx', '.ts', '.tsx'}:
            return self.parse_javascript(content)
        
        # Other files - just count lines
        else:
            result = ParseResult()
            result.line_count = len(content.splitlines())
            return result

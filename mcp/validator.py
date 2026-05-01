"""
Code Validator - Safety checks for dynamically generated code
"""
import ast
import re
from typing import Tuple, List, Optional


class CodeValidator:
    """Validates generated code for safety"""
    
    # Allowed imports
    ALLOWED_IMPORTS = {
        "requests",
        "json",
        "datetime",
        "time",
        "typing",
        "dataclasses",
        "collections",
        "itertools",
        "functools",
        "math",
        "random",
        "string",
        "re",
    }
    
    # Forbidden patterns
    FORBIDDEN_PATTERNS = [
        r'\beval\s*\(',
        r'\bexec\s*\(',
        r'\bcompile\s*\(',
        r'\b__import__\s*\(',
        r'\bopen\s*\(',
        r'\bfile\s*\(',
        r'\binput\s*\(',
        r'\bos\.',
        r'\bsys\.',
        r'\bsubprocess\.',
        r'\bshutil\.',
        r'\bpickle\.',
        r'\bsocket\.',
        r'\bftplib\.',
        r'\btelnetlib\.',
    ]
    
    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    def validate(self, code: str) -> Tuple[bool, List[str], List[str]]:
        """
        Validate code for safety
        
        Args:
            code: Python code to validate
            
        Returns:
            Tuple of (is_valid, errors, warnings)
        """
        self.errors = []
        self.warnings = []
        
        # Check for empty code
        if not code or not code.strip():
            self.errors.append("Code is empty")
            return False, self.errors, self.warnings
        
        # Check syntax with AST
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            self.errors.append(f"Syntax error: {e}")
            return False, self.errors, self.warnings
        
        # Validate AST
        self._validate_ast(tree)
        
        # Check forbidden patterns
        self._check_forbidden_patterns(code)
        
        # Check imports
        self._check_imports(tree)
        
        # Check for function definition
        self._check_function_definition(tree)
        
        is_valid = len(self.errors) == 0
        return is_valid, self.errors, self.warnings
    
    def _validate_ast(self, tree: ast.AST):
        """Validate AST structure"""
        for node in ast.walk(tree):
            # Check for dangerous operations
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    func_name = node.func.id
                    if func_name in ['eval', 'exec', 'compile', '__import__']:
                        self.errors.append(f"Forbidden function call: {func_name}")
            
            # Check for attribute access to dangerous modules
            if isinstance(node, ast.Attribute):
                if isinstance(node.value, ast.Name):
                    module_name = node.value.id
                    if module_name in ['os', 'sys', 'subprocess', 'shutil']:
                        self.errors.append(f"Access to forbidden module: {module_name}")
    
    def _check_forbidden_patterns(self, code: str):
        """Check for forbidden patterns in code"""
        for pattern in self.FORBIDDEN_PATTERNS:
            if re.search(pattern, code, re.IGNORECASE):
                self.errors.append(f"Forbidden pattern detected: {pattern}")
    
    def _check_imports(self, tree: ast.AST):
        """Check that only allowed imports are used"""
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    module = alias.name.split('.')[0]
                    if module not in self.ALLOWED_IMPORTS:
                        self.errors.append(f"Forbidden import: {module}")
            
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    module = node.module.split('.')[0]
                    if module not in self.ALLOWED_IMPORTS:
                        self.errors.append(f"Forbidden import from: {module}")
    
    def _check_function_definition(self, tree: ast.AST):
        """Check that code contains at least one function definition"""
        has_function = False
        function_names = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                has_function = True
                function_names.append(node.name)
                
                # Check for docstring
                if not ast.get_docstring(node):
                    self.warnings.append(f"Function '{node.name}' missing docstring")
                
                # Check for type hints
                if not node.returns:
                    self.warnings.append(f"Function '{node.name}' missing return type hint")
        
        if not has_function:
            self.errors.append("Code must contain at least one function definition")
    
    def extract_function_info(self, code: str) -> Optional[dict]:
        """
        Extract function information from code
        
        Args:
            code: Python code
            
        Returns:
            Dictionary with function info or None if invalid
        """
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return None
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Get function name
                func_name = node.name
                
                # Get parameters
                params = []
                for arg in node.args.args:
                    param_info = {"name": arg.arg}
                    if arg.annotation:
                        param_info["type"] = ast.unparse(arg.annotation)
                    params.append(param_info)
                
                # Get return type
                return_type = None
                if node.returns:
                    return_type = ast.unparse(node.returns)
                
                # Get docstring
                docstring = ast.get_docstring(node)
                
                return {
                    "name": func_name,
                    "parameters": params,
                    "return_type": return_type,
                    "docstring": docstring
                }
        
        return None
    
    def sanitize_code(self, code: str) -> str:
        """
        Sanitize code by removing comments and extra whitespace
        
        Args:
            code: Python code
            
        Returns:
            Sanitized code
        """
        # Remove comments
        lines = []
        for line in code.split('\n'):
            # Remove inline comments but keep strings
            if '#' in line:
                # Simple approach: remove # and everything after if not in string
                # This is basic and might need improvement
                if '"' not in line and "'" not in line:
                    line = line.split('#')[0]
            lines.append(line)
        
        code = '\n'.join(lines)
        
        # Remove extra blank lines
        code = re.sub(r'\n\s*\n\s*\n', '\n\n', code)
        
        return code.strip()


# Global validator instance
validator = CodeValidator()

# Made with Bob

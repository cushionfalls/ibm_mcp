"""
MCP Generator - Dynamic tool creation via Gemini
"""
import json
from typing import Dict, Any, Optional, Tuple
import google.generativeai as genai

from config import config
from mcp.validator import validator


class MCPGenerator:
    """Generates tools dynamically using Gemini"""
    
    def __init__(self):
        """Initialize the generator with Gemini client"""
        if not config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required")
        
        genai.configure(api_key=config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(config.GEMINI_MODEL)
    
    def generate_tool(
        self, 
        task_description: str,
        tool_name: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]], Optional[str]]:
        """
        Generate a tool function based on task description
        
        Args:
            task_description: Description of what the tool should do
            tool_name: Suggested tool name (optional)
            context: Additional context (available APIs, etc.)
            
        Returns:
            Tuple of (success, code, metadata, error_message)
        """
        context = context or {}
        
        # Build the prompt
        prompt = self._build_generation_prompt(task_description, tool_name, context)
        
        try:
            # Call Gemini
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=config.GEMINI_MAX_TOKENS,
                    temperature=config.GEMINI_TEMPERATURE,
                )
            )
            
            # Extract code from response
            generated_code = response.text.strip()
            
            # Clean up markdown code blocks if present
            generated_code = self._extract_code_from_markdown(generated_code)
            
            # Validate the generated code
            is_valid, errors, warnings = validator.validate(generated_code)
            
            if not is_valid:
                error_msg = f"Generated code validation failed: {'; '.join(errors)}"
                return False, None, None, error_msg
            
            # Extract function metadata
            func_info = validator.extract_function_info(generated_code)
            if not func_info:
                return False, None, None, "Could not extract function information"
            
            # Build metadata
            metadata = {
                "name": func_info["name"],
                "description": func_info.get("docstring", task_description),
                "parameters": self._build_parameter_schema(func_info["parameters"]),
                "warnings": warnings
            }
            
            return True, generated_code, metadata, None
            
        except Exception as e:
            return False, None, None, f"Generation error: {str(e)}"
    
    def enhance_tool(
        self,
        existing_code: str,
        enhancement_description: str
    ) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]], Optional[str]]:
        """
        Enhance an existing tool with new functionality
        
        Args:
            existing_code: Current tool code
            enhancement_description: Description of enhancement
            
        Returns:
            Tuple of (success, code, metadata, error_message)
        """
        prompt = self._build_enhancement_prompt(existing_code, enhancement_description)
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=config.GEMINI_MAX_TOKENS,
                    temperature=config.GEMINI_TEMPERATURE,
                )
            )
            
            enhanced_code = response.text.strip()
            enhanced_code = self._extract_code_from_markdown(enhanced_code)
            
            # Validate
            is_valid, errors, warnings = validator.validate(enhanced_code)
            if not is_valid:
                return False, None, None, f"Validation failed: {'; '.join(errors)}"
            
            # Extract metadata
            func_info = validator.extract_function_info(enhanced_code)
            if not func_info:
                return False, None, None, "Could not extract function information"
            
            metadata = {
                "name": func_info["name"],
                "description": func_info.get("docstring", enhancement_description),
                "parameters": self._build_parameter_schema(func_info["parameters"]),
                "warnings": warnings
            }
            
            return True, enhanced_code, metadata, None
            
        except Exception as e:
            return False, None, None, f"Enhancement error: {str(e)}"
    
    def _build_generation_prompt(
        self, 
        task_description: str,
        tool_name: Optional[str],
        context: Dict[str, Any]
    ) -> str:
        """Build prompt for tool generation"""
        
        api_docs = context.get("api_docs", self._get_default_api_docs())
        suggested_name = tool_name or "generated_tool"
        
        prompt = f"""Generate a Python function for the following task:

Task: {task_description}

Requirements:
1. Function name: {suggested_name} (use snake_case)
2. Include type hints for all parameters
3. Include a comprehensive docstring
4. Use try/except for error handling
5. Return a dictionary with 'status' and 'data' keys
6. Only use these imports: requests, json, datetime, time, typing

Available APIs and their usage:
{api_docs}

Important:
- Do NOT use eval, exec, compile, or __import__
- Do NOT access os, sys, subprocess, or file system
- Do NOT use input() or open()
- Keep the code simple and focused
- Handle errors gracefully

Output ONLY the Python function code, no markdown formatting, no explanations."""

        return prompt
    
    def _build_enhancement_prompt(
        self,
        existing_code: str,
        enhancement_description: str
    ) -> str:
        """Build prompt for tool enhancement"""
        
        prompt = f"""Enhance the following Python function with this new functionality:

Enhancement: {enhancement_description}

Current Code:
```python
{existing_code}
```

Requirements:
1. Keep the same function name
2. Maintain existing functionality
3. Add the new enhancement
4. Update the docstring
5. Keep type hints
6. Maintain error handling
7. Return format: dict with 'status' and 'data' keys
8. Only use allowed imports: requests, json, datetime, time, typing

Output ONLY the enhanced Python function code, no markdown formatting, no explanations."""

        return prompt
    
    def _extract_code_from_markdown(self, text: str) -> str:
        """Extract code from markdown code blocks"""
        # Remove markdown code blocks
        if "```python" in text:
            text = text.split("```python")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        
        return text.strip()
    
    def _build_parameter_schema(self, parameters: list) -> Dict[str, Any]:
        """Build JSON schema for parameters"""
        properties = {}
        required = []
        
        for param in parameters:
            param_name = param["name"]
            param_type = param.get("type", "string")
            
            # Map Python types to JSON schema types
            type_map = {
                "str": "string",
                "int": "integer",
                "float": "number",
                "bool": "boolean",
                "dict": "object",
                "list": "array",
                "Dict": "object",
                "List": "array",
            }
            
            json_type = type_map.get(param_type, "string")
            
            properties[param_name] = {
                "type": json_type,
                "description": f"Parameter {param_name}"
            }
            
            # Assume all parameters are required unless they have defaults
            required.append(param_name)
        
        return {
            "properties": properties,
            "required": required
        }
    
    def _get_default_api_docs(self) -> str:
        """Get default API documentation"""
        return """
GitHub API:
- Endpoint: https://api.github.com/repos/{owner}/{repo}/pulls
- Headers: {"Authorization": "Bearer {token}"}
- Returns: List of pull requests

Discord Webhook:
- Method: POST to webhook URL
- Body: {"content": "message text"}
- Returns: 204 on success

OpenWeatherMap API:
- Endpoint: http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}
- Returns: Weather data JSON
"""


# Global generator instance
generator = MCPGenerator()

# Made with Bob

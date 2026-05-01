"""
Tool Registry - Thread-safe storage for dynamic tools
"""
import json
import threading
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class Tool:
    """Represents a tool in the registry"""
    name: str
    func: Callable
    description: str
    parameters: Dict[str, Any]
    code: Optional[str] = None
    created_at: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert tool to dictionary (excluding func)"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
            "code": self.code,
            "created_at": self.created_at or datetime.utcnow().isoformat()
        }


class ToolRegistry:
    """Thread-safe registry for managing tools"""
    
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
        self._lock = threading.Lock()
        self._load_builtin_tools()
    
    def _load_builtin_tools(self):
        """Load pre-built tools on initialization"""
        # This will be populated when we create the pre-built tools
        pass
    
    def register(
        self, 
        name: str, 
        func: Callable, 
        description: str, 
        parameters: Dict[str, Any],
        code: Optional[str] = None
    ) -> bool:
        """
        Register a new tool
        
        Args:
            name: Tool name (must be unique)
            func: Callable function
            description: Tool description
            parameters: Parameter schema
            code: Source code (for generated tools)
            
        Returns:
            True if registered successfully, False if name exists
        """
        with self._lock:
            if name in self._tools:
                return False
            
            tool = Tool(
                name=name,
                func=func,
                description=description,
                parameters=parameters,
                code=code,
                created_at=datetime.utcnow().isoformat()
            )
            self._tools[name] = tool
            return True
    
    def get(self, name: str) -> Optional[Tool]:
        """
        Get a tool by name
        
        Args:
            name: Tool name
            
        Returns:
            Tool object or None if not found
        """
        with self._lock:
            return self._tools.get(name)
    
    def exists(self, name: str) -> bool:
        """
        Check if a tool exists
        
        Args:
            name: Tool name
            
        Returns:
            True if tool exists
        """
        with self._lock:
            return name in self._tools
    
    def list_all(self) -> List[Dict[str, Any]]:
        """
        List all registered tools
        
        Returns:
            List of tool dictionaries (without func)
        """
        with self._lock:
            return [tool.to_dict() for tool in self._tools.values()]
    
    def update(
        self, 
        name: str, 
        func: Callable, 
        description: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        code: Optional[str] = None
    ) -> bool:
        """
        Update an existing tool
        
        Args:
            name: Tool name
            func: New callable function
            description: New description (optional)
            parameters: New parameters (optional)
            code: New source code (optional)
            
        Returns:
            True if updated successfully, False if tool doesn't exist
        """
        with self._lock:
            if name not in self._tools:
                return False
            
            tool = self._tools[name]
            tool.func = func
            if description:
                tool.description = description
            if parameters:
                tool.parameters = parameters
            if code:
                tool.code = code
            
            return True
    
    def remove(self, name: str) -> bool:
        """
        Remove a tool from registry
        
        Args:
            name: Tool name
            
        Returns:
            True if removed successfully, False if tool doesn't exist
        """
        with self._lock:
            if name in self._tools:
                del self._tools[name]
                return True
            return False
    
    def get_tool_names(self) -> List[str]:
        """
        Get list of all tool names
        
        Returns:
            List of tool names
        """
        with self._lock:
            return list(self._tools.keys())
    
    def count(self) -> int:
        """
        Get total number of registered tools
        
        Returns:
            Number of tools
        """
        with self._lock:
            return len(self._tools)
    
    def clear(self):
        """Clear all tools from registry"""
        with self._lock:
            self._tools.clear()
            self._load_builtin_tools()


# Global registry instance
registry = ToolRegistry()

# Made with Bob

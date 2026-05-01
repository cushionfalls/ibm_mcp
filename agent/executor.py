"""
Execution Engine - Safe tool execution with timeout and retry logic
"""
import time
import signal
import traceback
from typing import Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError

from config import config
from tools.registry import registry, Tool


@dataclass
class ExecutionResult:
    """Result of tool execution"""
    success: bool
    output: Any
    error: Optional[str] = None
    duration_ms: int = 0
    tool_name: str = ""
    timestamp: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "success": self.success,
            "output": self.output,
            "error": self.error,
            "duration_ms": self.duration_ms,
            "tool_name": self.tool_name,
            "timestamp": self.timestamp
        }


class ExecutionEngine:
    """Safe execution engine for tools"""
    
    def __init__(self, timeout: Optional[int] = None, max_retries: Optional[int] = None):
        """
        Initialize execution engine
        
        Args:
            timeout: Execution timeout in seconds (default from config)
            max_retries: Maximum retry attempts (default from config)
        """
        self.timeout = timeout or config.TOOL_TIMEOUT
        self.max_retries = max_retries or config.MAX_RETRIES
        self.executor = ThreadPoolExecutor(max_workers=5)
    
    def validate_params(self, tool: Tool, params: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """
        Validate parameters against tool schema
        
        Args:
            tool: Tool object
            params: Parameters to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        required_params = tool.parameters.get("required", [])
        
        # Check required parameters
        for param in required_params:
            if param not in params:
                return False, f"Missing required parameter: {param}"
        
        # Check parameter types if specified
        param_types = tool.parameters.get("properties", {})
        for param_name, param_value in params.items():
            if param_name in param_types:
                expected_type = param_types[param_name].get("type")
                if expected_type:
                    # Basic type checking
                    type_map = {
                        "string": str,
                        "integer": int,
                        "number": (int, float),
                        "boolean": bool,
                        "object": dict,
                        "array": list
                    }
                    expected_python_type = type_map.get(expected_type)
                    if expected_python_type and not isinstance(param_value, expected_python_type):
                        return False, f"Parameter '{param_name}' should be of type {expected_type}"
        
        return True, None
    
    def execute_with_timeout(self, func, **kwargs) -> Any:
        """
        Execute function with timeout
        
        Args:
            func: Function to execute
            **kwargs: Function arguments
            
        Returns:
            Function result
            
        Raises:
            TimeoutError: If execution exceeds timeout
        """
        future = self.executor.submit(func, **kwargs)
        try:
            result = future.result(timeout=self.timeout)
            return result
        except FuturesTimeoutError:
            future.cancel()
            raise TimeoutError(f"Execution exceeded {self.timeout} seconds")
    
    def execute(
        self, 
        tool_name: str, 
        params: Optional[Dict[str, Any]] = None,
        retry: bool = True
    ) -> ExecutionResult:
        """
        Execute a tool with safety checks
        
        Args:
            tool_name: Name of tool to execute
            params: Tool parameters
            retry: Whether to retry on failure
            
        Returns:
            ExecutionResult object
        """
        start_time = time.time()
        timestamp = datetime.utcnow().isoformat()
        params = params or {}
        
        # Get tool from registry
        tool = registry.get(tool_name)
        if not tool:
            return ExecutionResult(
                success=False,
                output=None,
                error=f"Tool '{tool_name}' not found in registry",
                duration_ms=int((time.time() - start_time) * 1000),
                tool_name=tool_name,
                timestamp=timestamp
            )
        
        # Validate parameters
        is_valid, error_msg = self.validate_params(tool, params)
        if not is_valid:
            return ExecutionResult(
                success=False,
                output=None,
                error=error_msg,
                duration_ms=int((time.time() - start_time) * 1000),
                tool_name=tool_name,
                timestamp=timestamp
            )
        
        # Execute with retry logic
        last_error = None
        attempts = self.max_retries if retry else 1
        
        for attempt in range(attempts):
            try:
                # Execute with timeout
                result = self.execute_with_timeout(tool.func, **params)
                
                duration_ms = int((time.time() - start_time) * 1000)
                
                return ExecutionResult(
                    success=True,
                    output=result,
                    error=None,
                    duration_ms=duration_ms,
                    tool_name=tool_name,
                    timestamp=timestamp
                )
                
            except TimeoutError as e:
                last_error = str(e)
                if attempt < attempts - 1:
                    time.sleep(config.RETRY_DELAY)
                    continue
                break
                
            except Exception as e:
                last_error = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
                if attempt < attempts - 1:
                    time.sleep(config.RETRY_DELAY)
                    continue
                break
        
        # All attempts failed
        duration_ms = int((time.time() - start_time) * 1000)
        return ExecutionResult(
            success=False,
            output=None,
            error=last_error,
            duration_ms=duration_ms,
            tool_name=tool_name,
            timestamp=timestamp
        )
    
    def execute_batch(
        self, 
        executions: list[tuple[str, Dict[str, Any]]]
    ) -> list[ExecutionResult]:
        """
        Execute multiple tools in sequence
        
        Args:
            executions: List of (tool_name, params) tuples
            
        Returns:
            List of ExecutionResult objects
        """
        results = []
        for tool_name, params in executions:
            result = self.execute(tool_name, params)
            results.append(result)
            
            # Stop on first failure
            if not result.success:
                break
        
        return results
    
    def shutdown(self):
        """Shutdown the executor"""
        self.executor.shutdown(wait=True)


# Global executor instance
executor = ExecutionEngine()

# Made with Bob

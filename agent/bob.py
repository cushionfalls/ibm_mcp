"""
Bob Agent - Main orchestration loop with state machine
"""
import asyncio
import json
from enum import Enum
from typing import Dict, Any, Optional, Callable
from datetime import datetime

from agent.planner import planner, PlannerDecision
from agent.executor import executor, ExecutionResult
from mcp.generator import generator
from mcp.validator import validator
from tools.registry import registry


class BobState(Enum):
    """Bob's operational states"""
    IDLE = "idle"
    PLANNING = "planning"
    GENERATING = "generating"
    VALIDATING = "validating"
    REGISTERING = "registering"
    EXECUTING = "executing"
    RESPONDING = "responding"
    ERROR = "error"


class BobEvent:
    """Event emitted by Bob"""
    
    def __init__(self, event_type: str, data: Dict[str, Any]):
        self.type = event_type
        self.data = data
        self.timestamp = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "type": self.type,
            "data": self.data,
            "timestamp": self.timestamp
        }


class BobAgent:
    """Main agent orchestrator"""
    
    def __init__(self, event_callback: Optional[Callable] = None):
        """
        Initialize Bob agent
        
        Args:
            event_callback: Async function to call with events
        """
        self.state = BobState.IDLE
        self.event_callback = event_callback
        self.conversation_history = []
    
    async def emit_event(self, event_type: str, data: Dict[str, Any]):
        """
        Emit an event
        
        Args:
            event_type: Type of event
            data: Event data
        """
        event = BobEvent(event_type, data)
        
        if self.event_callback:
            await self.event_callback(event)
    
    async def process_request(self, user_input: str) -> Dict[str, Any]:
        """
        Process a user request through the full agent loop
        
        Args:
            user_input: User's request
            
        Returns:
            Response dictionary
        """
        try:
            # Store in conversation history
            self.conversation_history.append({
                "role": "user",
                "content": user_input,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # PLANNING PHASE
            self.state = BobState.PLANNING
            await self.emit_event("planning", {
                "message": "Analyzing your request...",
                "user_input": user_input
            })
            
            decision = planner.plan(user_input)
            
            # Format tool name for display
            if decision.action == "plan_workflow":
                steps = decision.parameters.get("steps", [])
                tool_display = f"workflow ({len(steps)} steps)" if steps else "workflow"
            else:
                tool_display = decision.tool_name or "unknown"
            
            await self.emit_event("plan_complete", {
                "action": decision.action,
                "tool_name": tool_display,
                "reasoning": decision.reasoning
            })
            
            # Handle based on action
            if decision.action == "use_tool":
                return await self._handle_use_tool(decision)
            
            elif decision.action == "generate_tool":
                return await self._handle_generate_tool(decision, user_input)
            
            elif decision.action == "plan_workflow":
                return await self._handle_workflow(decision)
            
            else:
                return {
                    "success": False,
                    "message": f"Unknown action: {decision.action}",
                    "error": decision.reasoning
                }
        
        except Exception as e:
            self.state = BobState.ERROR
            await self.emit_event("error", {
                "message": "An error occurred",
                "error": str(e)
            })
            
            return {
                "success": False,
                "message": "An error occurred while processing your request",
                "error": str(e)
            }
        
        finally:
            self.state = BobState.IDLE
    
    async def _handle_use_tool(self, decision: PlannerDecision) -> Dict[str, Any]:
        """Handle using an existing tool"""
        
        tool_name = decision.tool_name
        params = decision.parameters
        
        # Check if tool exists
        if not registry.exists(tool_name):
            await self.emit_event("error", {
                "message": f"Tool '{tool_name}' not found",
                "suggestion": "Will try to generate it instead"
            })
            
            # Fallback to generation
            decision.action = "generate_tool"
            decision.task_description = f"Create tool: {tool_name}"
            return await self._handle_generate_tool(decision, "")
        
        # Execute tool
        self.state = BobState.EXECUTING
        await self.emit_event("executing", {
            "tool": tool_name,
            "parameters": params
        })
        
        result = executor.execute(tool_name, params)
        
        if result.success:
            # Format weather responses for better readability
            formatted_output = result.output
            if tool_name == "get_weather":
                from tools.weather import format_weather_summary
                formatted_output = format_weather_summary(result.output)
            elif tool_name == "send_weather_to_discord":
                # For weather Discord messages, show a success message
                if result.output.get("status") == "success":
                    formatted_output = "Weather information sent to Discord successfully! 🌤️"
                else:
                    formatted_output = result.output
            
            await self.emit_event("result", {
                "status": "success",
                "output": formatted_output,
                "duration_ms": result.duration_ms
            })
            
            return {
                "success": True,
                "message": f"Successfully executed {tool_name}",
                "output": formatted_output,
                "duration_ms": result.duration_ms
            }
        else:
            await self.emit_event("error", {
                "message": f"Execution failed: {result.error}",
                "tool": tool_name
            })
            
            return {
                "success": False,
                "message": f"Failed to execute {tool_name}",
                "error": result.error
            }
    
    async def _handle_generate_tool(
        self, 
        decision: PlannerDecision,
        user_input: str
    ) -> Dict[str, Any]:
        """Handle generating a new tool"""
        
        # GENERATING PHASE
        self.state = BobState.GENERATING
        await self.emit_event("generating", {
            "message": "Creating new tool...",
            "task": decision.task_description or user_input
        })
        
        # Generate tool code
        success, code, metadata, error = generator.generate_tool(
            task_description=decision.task_description or user_input,
            tool_name=decision.tool_name
        )
        
        if not success:
            await self.emit_event("error", {
                "message": "Tool generation failed",
                "error": error
            })
            
            return {
                "success": False,
                "message": "Failed to generate tool",
                "error": error
            }
        
        # VALIDATING PHASE
        self.state = BobState.VALIDATING
        await self.emit_event("validating", {
            "message": "Validating generated code...",
            "tool_name": metadata["name"]
        })
        
        # Code is already validated in generator, but emit event
        await self.emit_event("validation_complete", {
            "tool_name": metadata["name"],
            "warnings": metadata.get("warnings", [])
        })
        
        # REGISTERING PHASE
        self.state = BobState.REGISTERING
        await self.emit_event("registering", {
            "message": "Registering tool...",
            "tool_name": metadata["name"]
        })
        
        # Create function from code
        func = self._create_function_from_code(code, metadata["name"])
        
        if not func:
            return {
                "success": False,
                "message": "Failed to create function from generated code"
            }
        
        # Register tool
        registered = registry.register(
            name=metadata["name"],
            func=func,
            description=metadata["description"],
            parameters=metadata["parameters"],
            code=code
        )
        
        if not registered:
            return {
                "success": False,
                "message": f"Tool '{metadata['name']}' already exists"
            }
        
        await self.emit_event("tool_created", {
            "name": metadata["name"],
            "description": metadata["description"],
            "parameters": metadata["parameters"]
        })
        
        # Now execute the tool if we have parameters
        if decision.parameters:
            return await self._handle_use_tool(
                PlannerDecision(
                    action="use_tool",
                    tool_name=metadata["name"],
                    parameters=decision.parameters
                )
            )
        else:
            return {
                "success": True,
                "message": f"Tool '{metadata['name']}' created successfully",
                "tool": metadata
            }
    
    async def _handle_workflow(self, decision: PlannerDecision) -> Dict[str, Any]:
        """Handle multi-step workflow"""
        
        steps = decision.parameters.get("steps", [])
        
        if not steps:
            return {
                "success": False,
                "message": "No steps provided in workflow"
            }
        
        await self.emit_event("workflow_start", {
            "message": f"Executing {len(steps)}-step workflow...",
            "steps": steps
        })
        
        results = []
        previous_result = None
        
        for i, step in enumerate(steps, 1):
            try:
                tool_name = step.get("tool")
                params = step.get("params", {}).copy()  # Make a copy to avoid modifying original
                
                # If params reference previous result, inject it
                if previous_result and "{previous_result}" in str(params):
                    # Format the previous result nicely
                    if isinstance(previous_result, dict):
                        # For API responses, format as readable text
                        if previous_result.get("status") == "success":
                            formatted_result = json.dumps(previous_result.get("data", previous_result), indent=2)
                        else:
                            formatted_result = str(previous_result)
                    else:
                        formatted_result = str(previous_result)
                    
                    # Replace placeholder in params
                    for key, value in params.items():
                        if isinstance(value, str) and "{previous_result}" in value:
                            params[key] = value.replace("{previous_result}", formatted_result)
                
                await self.emit_event("workflow_step", {
                    "message": f"Step {i}/{len(steps)}: {tool_name}",
                    "tool": tool_name,
                    "parameters": {k: v for k, v in params.items() if k != "api_key" and k != "token" and k != "webhook_url"}  # Hide sensitive data
                })
                
                # Execute step
                self.state = BobState.EXECUTING
                result = executor.execute(tool_name, params)
                
                if result.success:
                    await self.emit_event("workflow_step_complete", {
                        "step": i,
                        "tool": tool_name,
                        "output": str(result.output)[:200] + "..." if len(str(result.output)) > 200 else result.output
                    })
                    results.append(result.output)
                    previous_result = result.output
                else:
                    await self.emit_event("workflow_step_failed", {
                        "step": i,
                        "tool": tool_name,
                        "error": result.error
                    })
                    return {
                        "success": False,
                        "message": f"Workflow failed at step {i}: {tool_name}",
                        "error": result.error,
                        "completed_steps": i - 1
                    }
            except Exception as e:
                await self.emit_event("workflow_step_failed", {
                    "step": i,
                    "tool": tool_name,
                    "error": str(e)
                })
                return {
                    "success": False,
                    "message": f"Workflow error at step {i}: {tool_name}",
                    "error": str(e),
                    "completed_steps": i - 1
                }
        
        await self.emit_event("workflow_complete", {
            "message": "All steps completed successfully",
            "total_steps": len(steps)
        })
        
        return {
            "success": True,
            "message": f"Workflow completed successfully ({len(steps)} steps)",
            "results": results
        }
    
    def _create_function_from_code(self, code: str, func_name: str) -> Optional[Callable]:
        """
        Create a callable function from code string
        
        Args:
            code: Python code containing function definition
            func_name: Name of the function to extract
            
        Returns:
            Callable function or None
        """
        try:
            # Create a namespace for execution
            namespace = {}
            
            # Execute the code to define the function
            exec(code, namespace)
            
            # Extract the function
            if func_name in namespace:
                return namespace[func_name]
            
            return None
            
        except Exception as e:
            return None
    
    def get_state(self) -> str:
        """Get current state"""
        return self.state.value
    
    def get_conversation_history(self) -> list:
        """Get conversation history"""
        return self.conversation_history
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []


# Create a default agent instance
bob = BobAgent()

# Made with Bob

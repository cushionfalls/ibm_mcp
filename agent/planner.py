"""
LLM Planner - Gemini-powered decision engine for Bob
"""
import json
from typing import Dict, Any, Optional, List
import google.generativeai as genai

from config import config
from tools.registry import registry


class PlannerDecision:
    """Represents a planning decision"""
    
    def __init__(
        self,
        action: str,
        tool_name: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        reasoning: Optional[str] = None,
        task_description: Optional[str] = None
    ):
        self.action = action  # "use_tool", "generate_tool", "plan_workflow"
        self.tool_name = tool_name
        self.parameters = parameters or {}
        self.reasoning = reasoning
        self.task_description = task_description
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "action": self.action,
            "tool_name": self.tool_name,
            "parameters": self.parameters,
            "reasoning": self.reasoning,
            "task_description": self.task_description
        }


class LLMPlanner:
    """Gemini-powered planner for Bob agent"""
    
    def __init__(self):
        """Initialize planner with Gemini client"""
        if not config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required")
        
        genai.configure(api_key=config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(config.GEMINI_MODEL)
    
    def plan(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> PlannerDecision:
        """
        Analyze user request and decide on action
        
        Args:
            user_input: User's request
            context: Additional context (conversation history, etc.)
            
        Returns:
            PlannerDecision object
        """
        context = context or {}
        
        # Get available tools
        available_tools = registry.list_all()
        
        # Build planning prompt
        prompt = self._build_planning_prompt(user_input, available_tools, context)
        
        try:
            # Call Gemini
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=2048,
                    temperature=0.3,  # Lower temperature for more consistent planning
                )
            )
            
            # Parse response
            response_text = response.text.strip()
            decision = self._parse_decision(response_text)
            
            return decision
            
        except Exception as e:
            # Fallback decision on error
            return PlannerDecision(
                action="error",
                reasoning=f"Planning error: {str(e)}"
            )
    
    def _build_planning_prompt(
        self,
        user_input: str,
        available_tools: List[Dict[str, Any]],
        context: Dict[str, Any]
    ) -> str:
        """Build the planning prompt for Gemini"""
        
        # Format available tools
        tools_list = "None" if not available_tools else "\n".join([
            f"- {tool['name']}: {tool['description']}"
            for tool in available_tools
        ])
        
        prompt = f"""You are Bob, an intelligent agent that can use and create tools to accomplish tasks.

Available Tools:
{tools_list}

User Request: {user_input}

Analyze the request and decide on the best action:

1. **use_tool**: If an existing tool can handle this request
   - Choose the most appropriate tool
   - Extract parameters from the user request
   
2. **generate_tool**: If you need to create a new tool
   - Provide a clear task description for tool generation
   - Suggest a good function name (snake_case)
   - Identify what parameters the tool will need
   
3. **plan_workflow**: If the task requires multiple steps
   - Break down into sequential steps
   - Identify which tools are needed for each step

Respond with a JSON object in this exact format:
{{
  "action": "use_tool" | "generate_tool" | "plan_workflow",
  "tool_name": "name_of_tool_to_use_or_create",
  "parameters": {{"param1": "value1", "param2": "value2"}},
  "reasoning": "brief explanation of your decision",
  "task_description": "clear description for tool generation (if action is generate_tool)"
}}

Important:
- Be specific with parameter values extracted from user input
- For GitHub repos, use format "owner/repo"
- For Discord, use the webhook URL from environment
- For weather, extract city name
- Keep reasoning concise

Output ONLY the JSON object, no additional text."""

        return prompt
    
    def _parse_decision(self, response_text: str) -> PlannerDecision:
        """Parse Gemini's response into a PlannerDecision"""
        try:
            # Try to extract JSON from response
            # Handle cases where Gemini might add extra text
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            # Parse JSON
            data = json.loads(response_text.strip())
            
            # Get parameters and inject environment values
            parameters = data.get("parameters", {})
            tool_name = data.get("tool_name", "")
            
            # Auto-inject Discord webhook URL if needed
            if tool_name and "discord" in tool_name.lower():
                if "webhook_url" not in parameters or not parameters.get("webhook_url"):
                    if config.DISCORD_WEBHOOK_URL:
                        parameters["webhook_url"] = config.DISCORD_WEBHOOK_URL
            
            # Auto-inject GitHub token if needed
            if tool_name and "github" in tool_name.lower():
                if "token" not in parameters or not parameters.get("token"):
                    if config.GITHUB_TOKEN:
                        parameters["token"] = config.GITHUB_TOKEN
            
            # Auto-inject OpenWeather API key if needed
            if tool_name and "weather" in tool_name.lower():
                if "api_key" not in parameters or not parameters.get("api_key"):
                    if config.OPENWEATHER_API_KEY:
                        parameters["api_key"] = config.OPENWEATHER_API_KEY
            
            return PlannerDecision(
                action=data.get("action", "generate_tool"),
                tool_name=tool_name,
                parameters=parameters,
                reasoning=data.get("reasoning"),
                task_description=data.get("task_description")
            )
            
        except json.JSONDecodeError as e:
            # Fallback: try to extract information from text
            return PlannerDecision(
                action="generate_tool",
                reasoning=f"Could not parse decision JSON: {str(e)}. Response: {response_text[:200]}"
            )
    
    def extract_parameters(
        self,
        user_input: str,
        parameter_schema: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Extract parameter values from user input based on schema
        
        Args:
            user_input: User's request
            parameter_schema: Expected parameter schema
            
        Returns:
            Dictionary of extracted parameters
        """
        required_params = parameter_schema.get("required", [])
        properties = parameter_schema.get("properties", {})
        
        if not required_params:
            return {}
        
        prompt = f"""Extract parameter values from the user input.

User Input: {user_input}

Required Parameters:
{json.dumps(properties, indent=2)}

Extract the values and respond with a JSON object containing the parameter values.
If a parameter cannot be determined from the input, use null.

Output ONLY the JSON object with parameter values."""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=1024,
                    temperature=0.1,
                )
            )
            
            response_text = response.text.strip()
            
            # Extract JSON
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            params = json.loads(response_text.strip())
            return params
            
        except Exception as e:
            return {}


# Global planner instance
planner = LLMPlanner()

# Made with Bob

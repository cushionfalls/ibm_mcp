"""
LLM Planner - Watson-powered decision engine for Bob
"""
import json
from typing import Dict, Any, Optional, List
from ibm_watson import AssistantV2
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
from ibm_watson import ApiException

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
    """Watson-powered planner for Bob agent"""
    
    def __init__(self):
        """Initialize planner with Watson Assistant client"""
        if not config.WATSON_API_KEY:
            raise ValueError("WATSON_API_KEY is required")
        if not config.WATSON_URL:
            raise ValueError("WATSON_URL is required")
        
        # Validate WATSON_ASSISTANT_ID
        if config.WATSON_ASSISTANT_ID and config.WATSON_ASSISTANT_ID in ['your_assistant_id_here', 'placeholder', '']:
            raise ValueError("WATSON_ASSISTANT_ID must be set to a valid assistant ID, not a placeholder value")
        
        # Set up Watson Assistant authentication
        authenticator = IAMAuthenticator(config.WATSON_API_KEY)
        self.assistant = AssistantV2(
            version=config.WATSON_VERSION,
            authenticator=authenticator
        )
        self.assistant.set_service_url(config.WATSON_URL)
        self.session_id = None  # Will be created when needed
    
    def cleanup(self):
        """Delete Watson Assistant session if it exists"""
        if self.session_id and config.WATSON_ASSISTANT_ID:
            try:
                self.assistant.delete_session(
                    assistant_id=config.WATSON_ASSISTANT_ID,
                    session_id=self.session_id
                ).get_result()
                self.session_id = None
            except Exception:
                # Silently ignore cleanup errors
                pass
    
    def __del__(self):
        """Cleanup session when planner is destroyed"""
        self.cleanup()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup session"""
        self.cleanup()
        return False
    
    def _detect_workflow_pattern(self, user_input: str) -> Optional[PlannerDecision]:
        """Detect common workflow patterns and return pre-built decision"""
        user_input_lower = user_input.lower()
        
        # Pattern: Simple Discord message (just send text to Discord)
        if ("send" in user_input_lower and "discord" in user_input_lower and
            "weather" not in user_input_lower and "github" not in user_input_lower):
            # Extract message content
            import re
            # Try to extract quoted text first
            quote_match = re.search(r'["\'](.+?)["\']', user_input)
            if quote_match:
                content = quote_match.group(1)
            else:
                # Extract text after "send"
                send_match = re.search(r'send\s+(.+?)\s+to\s+discord', user_input_lower)
                if send_match:
                    content = user_input[send_match.start(1):send_match.end(1)]
                else:
                    content = "Hello from Bob!"
            
            return PlannerDecision(
                action="use_tool",
                tool_name="send_discord_message",
                parameters={"webhook_url": config.DISCORD_WEBHOOK_URL, "content": content},
                reasoning="Simple Discord message"
            )
        
        # Pattern: Weather + Discord
        if ("weather" in user_input_lower and
            ("discord" in user_input_lower or "send" in user_input_lower)):
            # Extract city name
            import re
            city_match = re.search(r'(?:in|of|for)\s+([A-Za-z\s]+?)(?:\s+to|\s+and|,|$)', user_input, re.IGNORECASE)
            city = city_match.group(1).strip() if city_match else "Kathmandu"
            
            # Check if forecast is requested
            tool_name = "get_weather_forecast" if "forecast" in user_input_lower else "get_weather"
            
            return PlannerDecision(
                action="plan_workflow",
                reasoning="Detected weather + Discord workflow",
                parameters={
                    "steps": [
                        {"tool": tool_name, "params": {"city": city, "api_key": config.OPENWEATHER_API_KEY}},
                        {"tool": "send_discord_message", "params": {"webhook_url": config.DISCORD_WEBHOOK_URL, "content": "{previous_result}"}}
                    ]
                }
            )
        
        # Pattern: GitHub + Discord
        if (("github" in user_input_lower or "pr" in user_input_lower or "pull request" in user_input_lower) and
            ("discord" in user_input_lower or "send" in user_input_lower)):
            # Extract repo
            import re
            repo_match = re.search(r'([a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+)', user_input)
            if not repo_match:
                # Try to extract repo name only (without owner)
                repo_name_match = re.search(r'(?:repo|repository)\s+(?:named\s+)?([a-zA-Z0-9_-]+)', user_input_lower)
                if repo_name_match:
                    repo_name = repo_name_match.group(1)
                    # Default to user's repo (cushionfalls)
                    repo = f"cushionfalls/{repo_name}"
                else:
                    repo = None
            else:
                repo = repo_match.group(1)
            
            if not repo:
                # Cannot proceed without repo
                return PlannerDecision(
                    action="use_tool",
                    tool_name="ask_user",
                    parameters={"question": "Which repository would you like to check? Please provide in format 'owner/repo'"},
                    reasoning="Repository name not found in input"
                )
            
            return PlannerDecision(
                action="plan_workflow",
                reasoning="Detected GitHub + Discord workflow",
                parameters={
                    "steps": [
                        {"tool": "get_github_prs", "params": {"repo": repo, "token": config.GITHUB_TOKEN}},
                        {"tool": "send_discord_message", "params": {"webhook_url": config.DISCORD_WEBHOOK_URL, "content": "{previous_result}"}}
                    ]
                }
            )
        
        return None
    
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
        
        # First, check for common workflow patterns
        workflow_decision = self._detect_workflow_pattern(user_input)
        if workflow_decision:
            return workflow_decision
        
        # Get available tools
        available_tools = registry.list_all()
        
        # Build planning prompt
        prompt = self._build_planning_prompt(user_input, available_tools, context)
        
        try:
            # Create session if not exists
            if not self.session_id and config.WATSON_ASSISTANT_ID:
                session_response = self.assistant.create_session(
                    assistant_id=config.WATSON_ASSISTANT_ID
                ).get_result()
                self.session_id = session_response['session_id']
            
            # Call Watson Assistant
            if config.WATSON_ASSISTANT_ID and self.session_id:
                response = self.assistant.message(
                    assistant_id=config.WATSON_ASSISTANT_ID,
                    session_id=self.session_id,
                    input={
                        'message_type': 'text',
                        'text': prompt
                    }
                ).get_result()
                
                # Extract response text from Watson
                response_text = ""
                if 'output' in response and 'generic' in response['output']:
                    for item in response['output']['generic']:
                        if item.get('response_type') == 'text':
                            response_text += item.get('text', '')
                response_text = response_text.strip()
            else:
                # Fallback: use simple pattern matching if Watson not configured
                response_text = self._simple_fallback_planning(user_input, available_tools)
            decision = self._parse_decision(response_text)
            
            # If decision is error or has no valid action, try to infer from user input
            if decision.action == "error" or not decision.action:
                return self._fallback_decision(user_input, available_tools)
            
            return decision
            
        except Exception as e:
            # Cleanup session on error
            self.cleanup()
            # Fallback to intent detection
            return self._fallback_decision(user_input, available_tools)
    
    def _fallback_decision(self, user_input: str, available_tools: List[Dict[str, Any]]) -> PlannerDecision:
        """Fallback decision when Gemini fails - use simple keyword matching"""
        user_input_lower = user_input.lower()
        
        # Weather request
        if "weather" in user_input_lower:
            import re
            city_match = re.search(r'(?:in|of|for)\s+([A-Za-z\s]+?)(?:\s+,|\s+and|$)', user_input, re.IGNORECASE)
            city = city_match.group(1).strip() if city_match else "Kathmandu"
            
            tool_name = "get_weather_forecast" if "forecast" in user_input_lower else "get_weather"
            
            return PlannerDecision(
                action="use_tool",
                tool_name=tool_name,
                parameters={"city": city, "api_key": config.OPENWEATHER_API_KEY},
                reasoning="Fallback: Detected weather request"
            )
        
        # GitHub request
        if "github" in user_input_lower or "pr" in user_input_lower or "pull request" in user_input_lower:
            import re
            repo_match = re.search(r'([a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+)', user_input)
            repo = repo_match.group(1) if repo_match else "anthropics/anthropic-sdk-python"
            
            if "issue" in user_input_lower:
                tool_name = "list_github_issues"
            elif "repo" in user_input_lower or "repository" in user_input_lower:
                tool_name = "get_github_repo_info"
            else:
                tool_name = "get_github_prs"
            
            return PlannerDecision(
                action="use_tool",
                tool_name=tool_name,
                parameters={"repo": repo, "token": config.GITHUB_TOKEN},
                reasoning="Fallback: Detected GitHub request"
            )
        
        # Discord request
        if "discord" in user_input_lower and "send" in user_input_lower:
            import re
            quote_match = re.search(r'["\'](.+?)["\']', user_input)
            if quote_match:
                content = quote_match.group(1)
            else:
                send_match = re.search(r'send\s+(.+?)\s+to', user_input_lower)
                content = user_input[send_match.start(1):send_match.end(1)] if send_match else "Hello from Bob!"
            
            return PlannerDecision(
                action="use_tool",
                tool_name="send_discord_message",
                parameters={"webhook_url": config.DISCORD_WEBHOOK_URL, "content": content},
                reasoning="Fallback: Detected Discord message"
            )
        
        # If no pattern matches, return error
        return PlannerDecision(
            action="error",
            reasoning="Could not understand request. Please try rephrasing."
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

CRITICAL: Analyze if this request requires MULTIPLE actions:
- Keywords like "and", "then", "send to", "post to" indicate multiple steps
- Example: "get weather AND send to discord" = 2 steps (get_weather + send_discord_message)
- Example: "get PRs and send to discord" = 2 steps (get_github_prs + send_discord_message)

Choose the action:

1. **plan_workflow**: If request has MULTIPLE actions (look for "and", "send to", "post to")
   Format:
   {{
     "action": "plan_workflow",
     "reasoning": "Request requires X steps: step1, step2",
     "parameters": {{
       "steps": [
         {{"tool": "get_weather", "params": {{"city": "Kathmandu", "api_key": "auto"}}}},
         {{"tool": "send_discord_message", "params": {{"webhook_url": "auto", "content": "{{previous_result}}"}}}}
       ]
     }}
   }}

2. **use_tool**: If request needs only ONE existing tool
   Format:
   {{
     "action": "use_tool",
     "tool_name": "exact_tool_name_from_list",
     "parameters": {{"param": "value"}},
     "reasoning": "Using existing tool"
   }}

3. **generate_tool**: If no existing tool fits
   Format:
   {{
     "action": "generate_tool",
     "tool_name": "suggested_name",
     "task_description": "what the tool should do",
     "reasoning": "Need new tool"
   }}

IMPORTANT RULES:
- Use EXACT tool names from the available tools list
- For weather: city name required, api_key will be auto-injected
- For Discord: webhook_url will be auto-injected, use "{{previous_result}}" to reference previous step output
- If request says "send to discord" or "post to discord", it's a workflow with 2+ steps

Output ONLY valid JSON, no extra text."""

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
            # Call Watson Assistant for parameter extraction
            if config.WATSON_ASSISTANT_ID and self.session_id:
                response = self.assistant.message(
                    assistant_id=config.WATSON_ASSISTANT_ID,
                    session_id=self.session_id,
                    input={
                        'message_type': 'text',
                        'text': prompt
                    }
                ).get_result()
                
                # Extract response text from Watson
                response_text = ""
                if 'output' in response and 'generic' in response['output']:
                    for item in response['output']['generic']:
                        if item.get('response_type') == 'text':
                            response_text += item.get('text', '')
                response_text = response_text.strip()
            else:
                # Fallback to simple extraction
                response_text = self._simple_parameter_extraction(user_input, properties)
            
            # Extract JSON
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            params = json.loads(response_text.strip())
            return params
            
        except Exception as e:
            return {}
    
    def _simple_fallback_planning(self, user_input: str, available_tools: List[Dict]) -> str:
        """Simple fallback planning when Watson is not configured"""
        # Return a basic JSON response for common patterns
        user_lower = user_input.lower()
        
        if "weather" in user_lower:
            return json.dumps({
                "action": "use_tool",
                "tool_name": "get_weather",
                "reasoning": "User requested weather information"
            })
        elif "github" in user_lower or "pr" in user_lower:
            return json.dumps({
                "action": "use_tool",
                "tool_name": "get_github_prs",
                "reasoning": "User requested GitHub pull requests"
            })
        elif "discord" in user_lower:
            return json.dumps({
                "action": "use_tool",
                "tool_name": "send_discord_message",
                "reasoning": "User wants to send Discord message"
            })
        else:
            return json.dumps({
                "action": "error",
                "reasoning": "Could not determine appropriate action"
            })
    
    def _simple_parameter_extraction(self, user_input: str, properties: Dict) -> str:
        """Simple parameter extraction fallback"""
        import re
        params = {}
        
        # Extract common parameters
        if "city" in properties:
            city_match = re.search(r'(?:in|of|for)\s+([A-Za-z\s]+?)(?:\s|,|$)', user_input, re.IGNORECASE)
            params["city"] = city_match.group(1).strip() if city_match else "Kathmandu"
        
        if "repo" in properties:
            repo_match = re.search(r'([a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+)', user_input)
            if repo_match:
                params["repo"] = repo_match.group(1)
            else:
                repo_name_match = re.search(r'(?:repo|repository)\s+(?:named\s+)?([a-zA-Z0-9_-]+)', user_input.lower())
                if repo_name_match:
                    params["repo"] = f"cushionfalls/{repo_name_match.group(1)}"
        
        return json.dumps(params)


# Global planner instance
planner = LLMPlanner()

# Made with Bob

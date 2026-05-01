# 🏗️ Agentic Bob - Production Architecture Plan

## 🎯 Core Objective
Build a **live-demo-ready** agentic system where Bob (Claude-powered agent) dynamically creates, registers, and executes tools in real-time, with visible feedback for impressive demonstrations.

---

## 🧠 System Architecture

```mermaid
graph TD
    A[User Input] --> B[FastAPI Server]
    B --> C[Bob Agent Loop]
    C --> D{Decision: Planner}
    D -->|Need New Tool| E[MCP Generator]
    D -->|Use Existing Tool| F[Tool Registry]
    E --> G[Claude LLM]
    G --> H[Generated Tool Code]
    H --> I[Validate & Register]
    I --> F
    F --> J[Execution Engine]
    J --> K[External APIs]
    K --> L[GitHub API]
    K --> M[Discord Webhook]
    K --> N[Weather API]
    J --> O[SQLite Fallback]
    J --> P[WebSocket Events]
    P --> Q[Web UI]
    Q --> A
```

---

## 📦 Project Structure

```
agentic-bob/
├── main.py                      # FastAPI entry point + WebSocket server
├── config.py                    # Configuration management
├── .env.example                 # API key template
├── requirements.txt             # Dependencies
├── pyproject.toml              # Project metadata
│
├── agent/
│   ├── __init__.py
│   ├── bob.py                  # Main agent loop with state machine
│   ├── planner.py              # Claude-powered decision engine
│   └── executor.py             # Tool execution with safety checks
│
├── tools/
│   ├── __init__.py
│   ├── registry.py             # Thread-safe tool storage
│   ├── github.py               # GitHub API integration
│   ├── discord.py              # Discord webhook integration
│   └── weather.py              # OpenWeatherMap integration
│
├── mcp/
│   ├── __init__.py
│   ├── generator.py            # Dynamic tool creation via Claude
│   └── validator.py            # Code safety validation
│
├── db/
│   ├── __init__.py
│   ├── models.py               # SQLite schema
│   └── operations.py           # Database operations
│
├── static/
│   ├── css/
│   │   └── style.css           # Clean, modern UI styles
│   └── js/
│       └── app.js              # WebSocket client + UI updates
│
├── templates/
│   └── index.html              # Main web interface
│
├── demos/
│   ├── scenarios.json          # Pre-tested demo flows
│   └── demo_script.md          # Step-by-step demo guide
│
└── logs/
    └── .gitkeep
```

---

## 🔧 Technology Stack

### Backend
- **FastAPI**: Async web framework with WebSocket support
- **Anthropic Claude**: LLM for planning and tool generation
- **SQLite**: Lightweight persistence and fallback
- **Python 3.11+**: Modern Python features

### Frontend
- **Vanilla JavaScript**: No framework overhead
- **WebSocket**: Real-time event streaming
- **CSS Grid/Flexbox**: Responsive layout

### External APIs
- **GitHub REST API**: PR fetching, repo operations
- **Discord Webhooks**: Message posting
- **OpenWeatherMap**: Weather data

---

## 🎭 Core Components

### 1. Tool Registry (`tools/registry.py`)

**Purpose**: Thread-safe storage for dynamic tools

**Key Features**:
- Register tools with metadata (name, description, parameters)
- List available tools
- Retrieve tool by name
- Persist to SQLite
- Thread-safe operations

**Interface**:
```python
class ToolRegistry:
    def register(name: str, func: callable, description: str, params: dict)
    def get(name: str) -> Tool
    def list_all() -> List[Tool]
    def exists(name: str) -> bool
    def save_to_db()
```

---

### 2. Execution Engine (`agent/executor.py`)

**Purpose**: Safe, monitored tool execution

**Key Features**:
- Timeout handling (30s default)
- Retry logic (3 attempts)
- Error capture and formatting
- Execution logging
- Result validation

**Safety Checks**:
- Parameter validation
- Timeout enforcement
- Exception handling
- Resource limits

**Interface**:
```python
class Executor:
    def execute(tool_name: str, **kwargs) -> ExecutionResult
    def execute_with_timeout(func, timeout: int)
    def validate_params(tool: Tool, params: dict)
```

---

### 3. LLM Planner (`agent/planner.py`)

**Purpose**: Claude-powered decision making

**Responsibilities**:
1. Analyze user request
2. Check available tools
3. Decide: use existing tool OR generate new tool
4. Extract parameters from user input
5. Plan multi-step workflows

**Prompt Structure**:
```
System: You are Bob, an agentic assistant...
Available Tools: [list from registry]
User Request: {user_input}

Decide:
1. Can existing tool handle this? → use_tool
2. Need new tool? → generate_tool
3. Need multiple steps? → plan_workflow

Output JSON:
{
  "action": "use_tool" | "generate_tool" | "plan_workflow",
  "tool_name": "...",
  "parameters": {...},
  "reasoning": "..."
}
```

---

### 4. MCP Generator (`mcp/generator.py`)

**Purpose**: Dynamic tool creation via Claude

**Process**:
1. Receive tool specification from planner
2. Generate Python function via Claude
3. Validate generated code (AST parsing)
4. Test execution in sandbox
5. Register if valid

**Prompt Template**:
```
Generate a Python function for: {task_description}

Requirements:
- Function name: snake_case
- Type hints for all parameters
- Docstring with description
- Error handling
- Return dict with status and data
- Use only: requests, json, datetime

Available APIs:
- GitHub: {github_docs}
- Discord: {discord_docs}
- Weather: {weather_docs}

Output only the function code, no explanations.
```

**Validation**:
- AST parsing (syntax check)
- Forbidden imports check (os, subprocess, eval)
- Parameter validation
- Dry-run test

---

### 5. Bob Agent Loop (`agent/bob.py`)

**Purpose**: Main orchestration logic

**State Machine**:
```
IDLE → PLANNING → GENERATING → EXECUTING → RESPONDING → IDLE
```

**Event Streaming**:
- Emit events via WebSocket for UI updates
- Event types: planning, tool_created, executing, result, error

**Interface**:
```python
class BobAgent:
    def process_request(user_input: str) -> Response
    def emit_event(event_type: str, data: dict)
    def handle_error(error: Exception)
```

---

## 🔌 Pre-built Tools

### GitHub Tool (`tools/github.py`)

**Functions**:
- `get_pull_requests(repo: str, token: str)` → List PRs
- `get_repo_info(repo: str, token: str)` → Repo metadata
- `list_issues(repo: str, token: str)` → Open issues

**Error Handling**:
- Invalid token → Clear error message
- Rate limiting → Retry with backoff
- Network errors → Fallback to cached data

---

### Discord Tool (`tools/discord.py`)

**Functions**:
- `send_message(webhook_url: str, content: str)` → Post message
- `send_embed(webhook_url: str, embed: dict)` → Rich message

**Validation**:
- Webhook URL format check
- Content length limits
- Rate limit awareness

---

### Weather Tool (`tools/weather.py`)

**Functions**:
- `get_current_weather(city: str, api_key: str)` → Current conditions
- `get_forecast(city: str, api_key: str)` → 5-day forecast

**Features**:
- City name normalization
- Unit conversion (Celsius/Fahrenheit)
- Cache results (5 min TTL)

---

## 🌐 FastAPI Server (`main.py`)

**Endpoints**:

### REST API
- `POST /api/chat` → Process user message
- `GET /api/tools` → List available tools
- `GET /api/history` → Execution history

### WebSocket
- `WS /ws` → Real-time event stream

**Event Types**:
```json
{
  "type": "planning",
  "data": {"message": "Analyzing request..."}
}

{
  "type": "tool_created",
  "data": {"name": "github_to_discord", "description": "..."}
}

{
  "type": "executing",
  "data": {"tool": "github_to_discord", "params": {...}}
}

{
  "type": "result",
  "data": {"status": "success", "output": {...}}
}

{
  "type": "error",
  "data": {"message": "...", "details": "..."}
}
```

---

## 🎨 Web Interface

### Layout
```
┌─────────────────────────────────────┐
│  🤖 Agentic Bob - Live Demo         │
├─────────────────────────────────────┤
│  [Input Box]              [Send]    │
├─────────────────────────────────────┤
│  Event Stream:                      │
│  ✓ Planning...                      │
│  ✓ Tool created: github_to_discord  │
│  ⚡ Executing...                     │
│  ✓ Result: Message sent!            │
├─────────────────────────────────────┤
│  Available Tools: [3]               │
│  • get_github_prs                   │
│  • send_discord_message             │
│  • github_to_discord                │
└─────────────────────────────────────┘
```

### Features
- Real-time event updates
- Tool registry display
- Execution history
- Error highlighting
- Copy-paste friendly output

---

## 🛡️ Safety & Resilience

### Code Validation
- AST parsing before execution
- Whitelist imports only
- No eval/exec/compile
- Timeout enforcement

### Error Recovery
- Graceful degradation
- SQLite fallback if APIs fail
- Cached responses
- Clear error messages

### Rate Limiting
- GitHub: 60 req/hour (unauthenticated), 5000 (authenticated)
- Discord: 30 req/min per webhook
- Weather: 60 req/min (free tier)

**Strategy**: Implement exponential backoff and caching

---

## 📊 SQLite Schema

```sql
CREATE TABLE tools (
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    description TEXT,
    code TEXT NOT NULL,
    parameters TEXT,  -- JSON
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE executions (
    id INTEGER PRIMARY KEY,
    tool_name TEXT NOT NULL,
    parameters TEXT,  -- JSON
    result TEXT,      -- JSON
    status TEXT,      -- success/error
    duration_ms INTEGER,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE cache (
    key TEXT PRIMARY KEY,
    value TEXT,
    expires_at TIMESTAMP
);
```

---

## 🎬 Demo Scenarios

### Scenario 1: Basic Flow
**User**: "Check GitHub PRs and send to Discord"

**Bob's Actions**:
1. ✓ Planning: Analyze request
2. ✓ Check registry: No matching tool
3. ✓ Generate tool: `github_to_discord`
4. ✓ Validate & register
5. ✓ Execute with params
6. ✓ Show result in Discord

**Time**: ~10 seconds

---

### Scenario 2: Tool Extension
**User**: "Now add weather to the message"

**Bob's Actions**:
1. ✓ Planning: Modify existing tool
2. ✓ Generate updated version
3. ✓ Re-register tool
4. ✓ Execute with weather API
5. ✓ Show enhanced Discord message

**Time**: ~8 seconds

---

### Scenario 3: Fallback Demo
**User**: "Create a task tracker"

**Bob's Actions** (if APIs unavailable):
1. ✓ Planning: Use SQLite
2. ✓ Generate tool: `create_task_table`
3. ✓ Execute: CREATE TABLE
4. ✓ Generate tool: `add_task`
5. ✓ Execute: INSERT
6. ✓ Show results

**Time**: ~12 seconds

---

## 🚀 Deployment Checklist

### Pre-Demo Setup
- [ ] Test all API keys
- [ ] Verify Discord webhook
- [ ] Check GitHub token scopes
- [ ] Test weather API
- [ ] Run demo scenarios 3x
- [ ] Prepare fallback data
- [ ] Clear logs and cache
- [ ] Test WebSocket connection

### Environment Variables
```bash
ANTHROPIC_API_KEY=sk-ant-...
GITHUB_TOKEN=ghp_...
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
OPENWEATHER_API_KEY=...
```

### Quick Start
```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your keys

# Run server
uvicorn main:app --reload

# Open browser
http://localhost:8000
```

---

## ⚠️ Common Pitfalls & Solutions

### Issue: GitHub API Rate Limit
**Solution**: Use authenticated requests, implement caching

### Issue: Discord Webhook Fails Silently
**Solution**: Validate webhook URL format, check response status

### Issue: LLM Generates Invalid Code
**Solution**: AST validation, retry with clearer prompt

### Issue: WebSocket Disconnects
**Solution**: Implement reconnection logic, heartbeat pings

### Issue: Demo Freezes
**Solution**: Timeout all operations, show loading states

---

## 📈 Success Metrics

**Demo is successful if**:
- ✅ Tool created in <10 seconds
- ✅ Tool executes without errors
- ✅ Real external API call visible
- ✅ UI updates in real-time
- ✅ Error recovery works
- ✅ Audience sees "something real happen"

---

## 🎯 Next Steps

1. **Review this architecture** - Confirm approach
2. **Switch to Code mode** - Begin implementation
3. **Build iteratively** - Test each component
4. **Run demo scenarios** - Validate end-to-end
5. **Polish UI** - Make it visually impressive
6. **Practice demo** - Rehearse 3-5 times

---

## 💡 Pro Tips for Live Demo

1. **Pre-warm the system**: Run a test query before demo starts
2. **Have fallback ready**: SQLite demo if WiFi fails
3. **Show the code**: Display generated tool code in UI
4. **Narrate actions**: Explain what Bob is doing
5. **Keep it simple**: Don't try complex multi-step flows first
6. **Time buffer**: Plan for 2x expected time
7. **Error = opportunity**: Show error recovery as a feature

---

**This architecture prioritizes**:
- ✅ Reliability over complexity
- ✅ Visibility over intelligence
- ✅ Speed over perfection
- ✅ Demo-readiness over features

**Ready to build? Let's switch to Code mode and start implementing! 🚀**
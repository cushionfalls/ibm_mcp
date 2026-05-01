# 🛠️ Implementation Guide - Step-by-Step

This guide provides the exact order and details for implementing the Agentic Bob system.

---

## 📋 Implementation Order (Critical Path)

### Phase 1: Foundation (Day 1)
1. Project structure setup
2. Dependencies configuration
3. Configuration management
4. Basic logging setup

### Phase 2: Core Systems (Day 2)
5. Tool registry implementation
6. Execution engine with safety
7. Database models and operations
8. Pre-built tools (GitHub, Discord, Weather)

### Phase 3: Intelligence (Day 3)
9. LLM planner with Claude
10. MCP generator with validation
11. Bob agent loop with state machine

### Phase 4: Interface (Day 4)
12. FastAPI server with WebSocket
13. Web UI with real-time updates
14. Error handling and logging

### Phase 5: Demo Prep (Day 5)
15. Demo scenarios creation
16. Testing and validation
17. Documentation and rehearsal

---

## 🔨 Detailed Implementation Steps

### Step 1: Project Structure Setup

**Create directories**:
```bash
mkdir -p agent tools mcp db static/css static/js templates demos logs
touch agent/__init__.py tools/__init__.py mcp/__init__.py db/__init__.py
```

**Files to create**:
- `agent/__init__.py` (empty)
- `tools/__init__.py` (empty)
- `mcp/__init__.py` (empty)
- `db/__init__.py` (empty)
- `logs/.gitkeep`

---

### Step 2: Dependencies Configuration

**Update `pyproject.toml`**:
```toml
[project]
name = "agentic-bob"
version = "0.1.0"
description = "Dynamic agentic system with tool generation"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.109.0",
    "uvicorn[standard]>=0.27.0",
    "anthropic>=0.18.0",
    "requests>=2.31.0",
    "python-dotenv>=1.0.0",
    "jinja2>=3.1.3",
    "websockets>=12.0",
    "aiosqlite>=0.19.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "black>=23.12.0",
    "ruff>=0.1.0",
]
```

**Create `requirements.txt`**:
```txt
fastapi>=0.109.0
uvicorn[standard]>=0.27.0
anthropic>=0.18.0
requests>=2.31.0
python-dotenv>=1.0.0
jinja2>=3.1.3
websockets>=12.0
aiosqlite>=0.19.0
```

---

### Step 3: Configuration Management

**Create `config.py`**:
```python
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
    DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
    
    # Claude Settings
    CLAUDE_MODEL = "claude-3-5-sonnet-20241022"
    CLAUDE_MAX_TOKENS = 4096
    CLAUDE_TEMPERATURE = 0.7
    
    # Execution Settings
    TOOL_TIMEOUT = 30  # seconds
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds
    
    # Database
    DB_PATH = Path("db/agentic_bob.db")
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = Path("logs/bob.log")
    
    # Server
    HOST = "0.0.0.0"
    PORT = 8000
    
    # Cache
    CACHE_TTL = 300  # 5 minutes

config = Config()
```

**Create `.env.example`**:
```bash
# Anthropic API Key (Required)
ANTHROPIC_API_KEY=sk-ant-api03-...

# GitHub Personal Access Token (Optional but recommended)
GITHUB_TOKEN=ghp_...

# Discord Webhook URL (Optional)
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...

# OpenWeatherMap API Key (Optional)
OPENWEATHER_API_KEY=...

# Logging Level
LOG_LEVEL=INFO
```

---

### Step 4: Logging Setup

**Create `utils/logger.py`**:
```python
import logging
import sys
from pathlib import Path
from datetime import datetime

def setup_logger(name: str, log_file: Path = None, level=logging.INFO):
    """Set up structured logging"""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_format = logging.Formatter(
        '%(asctime)s | %(name)s | %(levelname)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_format = logging.Formatter(
            '%(asctime)s | %(name)s | %(levelname)s | %(message)s'
        )
        file_handler.setFormatter(file_format)
        logger.addHandler(file_handler)
    
    return logger
```

---

### Step 5: Tool Registry

**Key Features**:
- Thread-safe operations
- Tool metadata storage
- Persistence to SQLite
- Tool discovery

**Implementation Pattern**:
```python
class ToolRegistry:
    def __init__(self):
        self._tools = {}
        self._lock = threading.Lock()
    
    def register(self, name, func, description, params):
        with self._lock:
            # Store tool
            # Persist to DB
    
    def get(self, name):
        with self._lock:
            return self._tools.get(name)
```

---

### Step 6: Execution Engine

**Key Features**:
- Timeout enforcement
- Retry logic
- Error capture
- Result validation

**Safety Checks**:
1. Parameter validation
2. Timeout wrapper
3. Exception handling
4. Resource limits

**Implementation Pattern**:
```python
class Executor:
    def execute(self, tool_name, **kwargs):
        # Validate tool exists
        # Validate parameters
        # Execute with timeout
        # Handle errors
        # Return structured result
```

---

### Step 7: Database Models

**Schema**:
```sql
-- Tools table
CREATE TABLE IF NOT EXISTS tools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT,
    code TEXT NOT NULL,
    parameters TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Executions table
CREATE TABLE IF NOT EXISTS executions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tool_name TEXT NOT NULL,
    parameters TEXT,
    result TEXT,
    status TEXT,
    duration_ms INTEGER,
    error TEXT,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Cache table
CREATE TABLE IF NOT EXISTS cache (
    key TEXT PRIMARY KEY,
    value TEXT,
    expires_at TIMESTAMP
);
```

---

### Step 8: Pre-built Tools

**GitHub Tool** (`tools/github.py`):
```python
def get_pull_requests(repo: str, token: str = None):
    """Fetch pull requests from GitHub repository"""
    # Implementation with error handling
    # Rate limit awareness
    # Response formatting
```

**Discord Tool** (`tools/discord.py`):
```python
def send_message(webhook_url: str, content: str):
    """Send message to Discord via webhook"""
    # URL validation
    # Content formatting
    # Error handling
```

**Weather Tool** (`tools/weather.py`):
```python
def get_current_weather(city: str, api_key: str):
    """Get current weather for a city"""
    # API call
    # Response parsing
    # Caching
```

---

### Step 9: LLM Planner

**Prompt Template**:
```python
PLANNER_PROMPT = """You are Bob, an intelligent agent that can use and create tools.

Available Tools:
{tool_list}

User Request: {user_input}

Analyze the request and decide:
1. Can an existing tool handle this? → use_tool
2. Need to create a new tool? → generate_tool
3. Need multiple steps? → plan_workflow

Respond with JSON:
{{
  "action": "use_tool" | "generate_tool" | "plan_workflow",
  "tool_name": "name_of_tool",
  "parameters": {{}},
  "reasoning": "explanation"
}}
"""
```

---

### Step 10: MCP Generator

**Generation Prompt**:
```python
GENERATOR_PROMPT = """Generate a Python function for: {task_description}

Requirements:
- Function name: {suggested_name}
- Type hints for all parameters
- Comprehensive docstring
- Error handling with try/except
- Return dict with 'status' and 'data' keys
- Use only these imports: requests, json, datetime

Available APIs:
{api_docs}

Output ONLY the function code, no markdown or explanations.
"""
```

**Validation Steps**:
1. Parse with AST
2. Check for forbidden imports
3. Verify function signature
4. Test with mock data

---

### Step 11: Bob Agent Loop

**State Machine**:
```python
class BobState(Enum):
    IDLE = "idle"
    PLANNING = "planning"
    GENERATING = "generating"
    EXECUTING = "executing"
    RESPONDING = "responding"
    ERROR = "error"
```

**Event Emission**:
```python
async def emit_event(self, event_type: str, data: dict):
    event = {
        "type": event_type,
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    }
    await self.websocket.send_json(event)
```

---

### Step 12: FastAPI Server

**Main Structure**:
```python
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI(title="Agentic Bob")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    # Handle Bob interactions

@app.post("/api/chat")
async def chat(message: ChatMessage):
    # Process message
    pass
```

---

### Step 13: Web UI

**HTML Structure** (`templates/index.html`):
```html
<!DOCTYPE html>
<html>
<head>
    <title>Agentic Bob - Live Demo</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>🤖 Agentic Bob</h1>
        </header>
        
        <div class="chat-area">
            <div id="events"></div>
        </div>
        
        <div class="input-area">
            <input type="text" id="message" placeholder="Ask Bob...">
            <button id="send">Send</button>
        </div>
        
        <div class="tools-panel">
            <h3>Available Tools</h3>
            <div id="tools-list"></div>
        </div>
    </div>
    
    <script src="/static/js/app.js"></script>
</body>
</html>
```

**JavaScript** (`static/js/app.js`):
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    handleEvent(data);
};

function handleEvent(event) {
    switch(event.type) {
        case 'planning':
            showPlanning(event.data);
            break;
        case 'tool_created':
            showToolCreated(event.data);
            break;
        case 'executing':
            showExecuting(event.data);
            break;
        case 'result':
            showResult(event.data);
            break;
    }
}
```

---

## 🎬 Demo Scenarios

### Scenario 1: GitHub to Discord
```json
{
  "name": "GitHub to Discord",
  "user_input": "Check pull requests in anthropics/anthropic-sdk-python and send summary to Discord",
  "expected_flow": [
    "Planning",
    "Tool not found",
    "Generating github_to_discord",
    "Tool registered",
    "Executing",
    "Success: Message sent"
  ],
  "duration": "~10 seconds"
}
```

### Scenario 2: Weather Enhancement
```json
{
  "name": "Add Weather",
  "user_input": "Now include current weather in San Francisco in the message",
  "expected_flow": [
    "Planning",
    "Modifying existing tool",
    "Generating enhanced version",
    "Tool updated",
    "Executing",
    "Success: Enhanced message sent"
  ],
  "duration": "~8 seconds"
}
```

### Scenario 3: SQLite Fallback
```json
{
  "name": "Task Tracker",
  "user_input": "Create a simple task tracker",
  "expected_flow": [
    "Planning",
    "Using SQLite",
    "Creating table",
    "Adding sample tasks",
    "Querying tasks",
    "Success: 3 tasks created"
  ],
  "duration": "~12 seconds"
}
```

---

## ✅ Testing Checklist

### Unit Tests
- [ ] Tool registry operations
- [ ] Execution engine timeout
- [ ] Code validation
- [ ] Database operations

### Integration Tests
- [ ] End-to-end tool creation
- [ ] API integrations
- [ ] WebSocket communication
- [ ] Error recovery

### Demo Tests
- [ ] Run scenario 1 successfully
- [ ] Run scenario 2 successfully
- [ ] Run scenario 3 successfully
- [ ] Test with no internet
- [ ] Test with invalid API keys

---

## 🚀 Launch Sequence

### Pre-Demo (30 minutes before)
1. Clear logs and cache
2. Test all API keys
3. Run all demo scenarios
4. Verify WebSocket connection
5. Check Discord webhook
6. Prepare fallback data

### Demo Start
1. Open browser to localhost:8000
2. Show clean interface
3. Explain Bob's capabilities
4. Run scenario 1 (GitHub to Discord)
5. Show tool creation in real-time
6. Run scenario 2 (enhancement)
7. Show tool modification
8. (Optional) Run scenario 3 (fallback)

### Demo Script
```
"Hi, I'm going to show you Bob, an agentic system that can 
dynamically create and use tools.

Watch as I ask Bob to check GitHub pull requests and send 
them to Discord. Bob doesn't have this tool yet, so he'll 
create it on the fly.

[Type command]

See? Bob is:
1. Planning the task
2. Generating the tool code
3. Validating it
4. Executing it
5. And... there's the Discord message!

Now let's make it more interesting. Let's add weather data.

[Type command]

Bob is now modifying the existing tool to include weather.
And... done! The Discord message now includes weather.

This is the power of dynamic tool generation - Bob adapts 
to your needs in real-time."
```

---

## 🎯 Success Criteria

**Demo is successful if**:
- ✅ Tool created in <10 seconds
- ✅ Real API call visible (Discord message appears)
- ✅ UI updates in real-time
- ✅ No crashes or freezes
- ✅ Error recovery works (if needed)
- ✅ Audience reaction: "Wow, that's cool!"

---

## 📝 Post-Implementation

### Documentation
- [ ] Update README with setup instructions
- [ ] Document API endpoints
- [ ] Create troubleshooting guide
- [ ] Add architecture diagrams

### Polish
- [ ] Clean up code comments
- [ ] Format with Black
- [ ] Run linter
- [ ] Update dependencies

### Backup Plan
- [ ] Prepare video recording
- [ ] Have screenshots ready
- [ ] Prepare SQLite-only demo
- [ ] Test on different machine

---

**Ready to implement? Switch to Code mode and let's build this! 🚀**
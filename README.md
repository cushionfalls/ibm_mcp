# 🤖 Agentic Bob - Dynamic Tool Generation System

A production-ready agentic system where Bob (powered by Claude) dynamically creates, registers, and executes tools in real-time. Perfect for live demos showcasing the power of AI agents.

## 🎯 What Makes This Special?

Bob doesn't just chat - Bob **builds tools on the fly**:

1. **User**: "Check GitHub PRs and send to Discord"
2. **Bob**: *Creates `github_to_discord` tool*
3. **Bob**: *Executes it*
4. **Result**: Discord message appears! 🔥

Then you say: "Now add weather to the message"

Bob **modifies the tool** and runs it again with weather data included.

---

## 🏗️ Architecture

```
User Input → Bob Agent → Tool Generator (MCP) → Tool Registry → Execution Engine → External APIs
                ↓                                                                      ↓
            Claude LLM                                                          GitHub/Discord/Weather
                ↓                                                                      ↓
          WebSocket Events → Real-time UI Updates                              SQLite Fallback
```

**Key Components**:
- **Bob Agent**: Claude-powered decision maker
- **Tool Generator**: Creates Python functions dynamically
- **Tool Registry**: Thread-safe tool storage
- **Execution Engine**: Safe tool execution with timeouts
- **Web UI**: Real-time event streaming

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Anthropic API key
- (Optional) GitHub token, Discord webhook, Weather API key

### Installation

```bash
# Clone the repository
git clone <your-repo>
cd agentic-bob

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Run the server
uvicorn main:app --reload

# Open browser
http://localhost:8000
```

---

## 🔑 API Keys Setup

### 1. Anthropic API Key (Required)
1. Go to https://console.anthropic.com/
2. Create an account or sign in
3. Navigate to API Keys
4. Create a new key
5. Add to `.env`: `ANTHROPIC_API_KEY=sk-ant-...`

### 2. GitHub Token (Optional but Recommended)
1. Go to GitHub Settings → Developer Settings
2. Personal Access Tokens → Generate new token
3. Select scopes: `repo`, `read:org`
4. Add to `.env`: `GITHUB_TOKEN=ghp_...`

### 3. Discord Webhook (Optional)
1. Open Discord server
2. Server Settings → Integrations → Webhooks
3. Create webhook, copy URL
4. Add to `.env`: `DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...`

### 4. OpenWeatherMap API (Optional)
1. Go to https://openweathermap.org/api
2. Sign up for free tier
3. Get API key
4. Add to `.env`: `OPENWEATHER_API_KEY=...`

---

## 📖 Usage Examples

### Example 1: GitHub to Discord
```
User: "Check pull requests in anthropics/anthropic-sdk-python and send summary to Discord"

Bob's Actions:
✓ Planning: Analyzing request
✓ Tool not found: Need to create one
✓ Generating: github_to_discord function
✓ Validating: Code is safe
✓ Registering: Tool added to registry
✓ Executing: Calling GitHub API
✓ Executing: Posting to Discord
✓ Success: Message sent!

Time: ~10 seconds
```

### Example 2: Tool Enhancement
```
User: "Now include current weather in San Francisco"

Bob's Actions:
✓ Planning: Modifying existing tool
✓ Generating: Enhanced version with weather
✓ Validating: Code is safe
✓ Re-registering: Tool updated
✓ Executing: Fetching weather data
✓ Executing: Posting enhanced message
✓ Success: Weather included!

Time: ~8 seconds
```

### Example 3: SQLite Fallback (No Internet)
```
User: "Create a task tracker"

Bob's Actions:
✓ Planning: Using SQLite
✓ Generating: create_task_table function
✓ Executing: CREATE TABLE tasks
✓ Generating: add_task function
✓ Executing: INSERT INTO tasks
✓ Success: Task tracker ready!

Time: ~12 seconds
```

---

## 🎬 Demo Script

Perfect for live presentations:

### Setup (5 minutes before)
1. Clear logs: `rm logs/*.log`
2. Test APIs: `python test_apis.py`
3. Open browser to `localhost:8000`
4. Prepare Discord channel (visible to audience)

### Demo Flow (5 minutes)

**Opening** (30 seconds):
> "I'm going to show you Bob, an AI agent that doesn't just chat - 
> it creates tools on the fly to accomplish tasks."

**Demo 1** (2 minutes):
> "Let's ask Bob to check GitHub pull requests and send them to Discord.
> Bob doesn't have this tool yet, so watch as it creates one."

Type: `Check PRs in anthropics/anthropic-sdk-python and send to Discord`

**Point out**:
- Tool generation in real-time
- Code validation
- Actual Discord message appearing

**Demo 2** (2 minutes):
> "Now let's make it more interesting. Let's add weather data."

Type: `Now include current weather in San Francisco`

**Point out**:
- Tool modification
- Multiple API calls
- Enhanced Discord message

**Closing** (30 seconds):
> "This is the power of dynamic tool generation - Bob adapts to your 
> needs in real-time, creating and modifying tools as needed."

---

## 🛠️ Project Structure

```
agentic-bob/
├── main.py                    # FastAPI server + WebSocket
├── config.py                  # Configuration management
├── .env.example              # API key template
│
├── agent/
│   ├── bob.py                # Main agent loop
│   ├── planner.py            # Claude-powered planner
│   └── executor.py           # Tool execution engine
│
├── tools/
│   ├── registry.py           # Dynamic tool storage
│   ├── github.py             # GitHub API integration
│   ├── discord.py            # Discord webhook
│   └── weather.py            # Weather API
│
├── mcp/
│   ├── generator.py          # Tool code generation
│   └── validator.py          # Code safety checks
│
├── db/
│   ├── models.py             # SQLite schema
│   └── operations.py         # Database operations
│
├── static/
│   ├── css/style.css         # UI styles
│   └── js/app.js             # WebSocket client
│
├── templates/
│   └── index.html            # Web interface
│
└── demos/
    ├── scenarios.json        # Pre-tested flows
    └── demo_script.md        # Presentation guide
```

---

## 🔒 Safety Features

### Code Validation
- ✅ AST parsing before execution
- ✅ Whitelist imports only (requests, json, datetime)
- ✅ No eval/exec/compile allowed
- ✅ Timeout enforcement (30s default)

### Error Handling
- ✅ Graceful degradation
- ✅ SQLite fallback if APIs fail
- ✅ Retry logic with exponential backoff
- ✅ Clear error messages

### Rate Limiting
- ✅ GitHub: 5000 req/hour (authenticated)
- ✅ Discord: 30 req/min per webhook
- ✅ Weather: 60 req/min (free tier)

---

## 📊 API Endpoints

### REST API
- `GET /` - Web interface
- `POST /api/chat` - Process user message
- `GET /api/tools` - List available tools
- `GET /api/history` - Execution history

### WebSocket
- `WS /ws` - Real-time event stream

### Event Types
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
```

---

## 🧪 Testing

### Run Tests
```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# Demo scenarios
python demos/test_scenarios.py
```

### Manual Testing
```bash
# Test GitHub API
python -c "from tools.github import get_pull_requests; print(get_pull_requests('anthropics/anthropic-sdk-python'))"

# Test Discord webhook
python -c "from tools.discord import send_message; send_message('YOUR_WEBHOOK', 'Test')"

# Test Weather API
python -c "from tools.weather import get_current_weather; print(get_current_weather('San Francisco'))"
```

---

## 🐛 Troubleshooting

### Issue: "Anthropic API key not found"
**Solution**: Check `.env` file has `ANTHROPIC_API_KEY=sk-ant-...`

### Issue: "GitHub API rate limit exceeded"
**Solution**: Add `GITHUB_TOKEN` to `.env` for higher limits

### Issue: "Discord webhook failed"
**Solution**: Verify webhook URL format and test with curl:
```bash
curl -X POST YOUR_WEBHOOK_URL -H "Content-Type: application/json" -d '{"content":"test"}'
```

### Issue: "WebSocket connection failed"
**Solution**: Check if server is running on correct port (8000)

### Issue: "Tool generation timeout"
**Solution**: Increase `TOOL_TIMEOUT` in `config.py`

---

## 🎯 Demo Tips

### Do's ✅
- Pre-test all scenarios 3x before demo
- Have Discord channel visible to audience
- Explain what Bob is doing at each step
- Show the generated tool code
- Keep requests simple and clear

### Don'ts ❌
- Don't try complex multi-step flows first
- Don't assume WiFi will work (have fallback)
- Don't skip error handling demo
- Don't rush through tool creation
- Don't forget to show the actual result

### Backup Plan
If internet fails:
1. Switch to SQLite demo (task tracker)
2. Show pre-recorded video
3. Walk through code and architecture

---

## 📚 Additional Resources

- [Architecture Documentation](ARCHITECTURE.md)
- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [API Documentation](docs/API.md)
- [Contributing Guidelines](CONTRIBUTING.md)

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file

---

## 🙏 Acknowledgments

- Anthropic for Claude API
- FastAPI for the excellent web framework
- The open-source community

---

## 📞 Support

- Issues: [GitHub Issues](https://github.com/yourusername/agentic-bob/issues)
- Discussions: [GitHub Discussions](https://github.com/yourusername/agentic-bob/discussions)
- Email: your.email@example.com

---

**Built with ❤️ for impressive AI demos**

*Remember: The judges don't care if it's AGI. They care if something real happens on screen.* 🚀
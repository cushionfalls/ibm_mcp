# 🚀 Agentic Bob - Quick Start Guide

Get up and running in 5 minutes!

## 📋 Prerequisites

- Python 3.11 or higher
- pip or uv package manager
- API keys (at least Anthropic/Claude)

## ⚡ Quick Setup

### 1. Install Dependencies

**Using pip:**
```bash
pip install -r requirements.txt
```

**Using uv (recommended):**
```bash
uv pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```bash
# Required
ANTHROPIC_API_KEY=sk-ant-api03-...

# Optional (for full demos)
GITHUB_TOKEN=ghp_...
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
OPENWEATHER_API_KEY=...
```

### 3. Start the Server

**Using uvicorn:**
```bash
uvicorn main:app --reload
```

**Using uv:**
```bash
uv run python main.py
```

**Using Python directly:**
```bash
python main.py
```

### 4. Open Browser

Navigate to: **http://localhost:8000**

You should see the Agentic Bob interface! 🎉

## 🎯 Try Your First Demo

### Example 1: Simple Weather Query
```
Get current weather in San Francisco
```

**What happens:**
1. Bob analyzes your request
2. Creates a weather tool
3. Calls the weather API
4. Returns the result

### Example 2: GitHub to Discord (Full Demo)
```
Check pull requests in anthropics/anthropic-sdk-python and send summary to Discord
```

**What happens:**
1. Bob creates a combined tool
2. Fetches PRs from GitHub
3. Posts summary to Discord
4. You see the message appear in Discord!

### Example 3: Offline Demo (No APIs needed)
```
Create a simple task tracker with 3 sample tasks
```

**What happens:**
1. Bob creates SQLite database
2. Creates table and inserts tasks
3. Works completely offline

## 🔧 Troubleshooting

### "ANTHROPIC_API_KEY is required"
**Solution:** Add your Claude API key to `.env` file

### "Module not found"
**Solution:** Install dependencies: `pip install -r requirements.txt`

### "Port 8000 already in use"
**Solution:** Change port in `config.py` or kill the process using port 8000

### "WebSocket connection failed"
**Solution:** Refresh the page or restart the server

## 📚 Next Steps

1. **Read the full README** - Detailed documentation
2. **Check demos/demo_script.md** - Live presentation guide
3. **Explore demos/scenarios.json** - Pre-tested scenarios
4. **Review ARCHITECTURE.md** - System design details

## 🎓 Understanding the System

### Key Components

1. **Bob Agent** (`agent/bob.py`) - Main orchestrator
2. **Planner** (`agent/planner.py`) - Claude-powered decision making
3. **Generator** (`mcp/generator.py`) - Dynamic tool creation
4. **Validator** (`mcp/validator.py`) - Code safety checks
5. **Executor** (`agent/executor.py`) - Safe tool execution
6. **Registry** (`tools/registry.py`) - Tool storage

### How It Works

```
User Input → Planner → Generator → Validator → Registry → Executor → Result
              ↓           ↓           ↓          ↓          ↓
            Claude      Claude      AST       Thread     Timeout
                                   Check      Safe      Protected
```

## 💡 Tips for Best Results

### Writing Good Requests

✅ **Good:**
- "Check GitHub PRs and send to Discord"
- "Get weather in San Francisco"
- "Create a task tracker"

❌ **Avoid:**
- Vague requests: "Do something"
- Too complex: "Build a full web app"
- Unsafe operations: "Delete all files"

### API Key Best Practices

- Never commit `.env` to git
- Use environment-specific keys
- Rotate keys regularly
- Monitor API usage

## 🐛 Common Issues

### Issue: Tool generation is slow
**Cause:** Claude API latency
**Solution:** Normal for first request, subsequent requests are faster

### Issue: GitHub rate limit
**Cause:** Using unauthenticated requests
**Solution:** Add `GITHUB_TOKEN` to `.env`

### Issue: Discord webhook fails
**Cause:** Invalid webhook URL
**Solution:** Verify URL format and webhook still exists

## 📊 Monitoring

### View Logs
```bash
tail -f logs/bob.log
```

### Check Database
```bash
sqlite3 db/agentic_bob.db
.tables
SELECT * FROM tools;
```

### API Health Check
```bash
curl http://localhost:8000/api/health
```

## 🎬 Ready for Demo?

1. Follow `demos/demo_script.md`
2. Test all scenarios first
3. Have Discord visible
4. Prepare fallback plan

## 🆘 Need Help?

- Check `README.md` for detailed docs
- Review `ARCHITECTURE.md` for system design
- See `IMPLEMENTATION_GUIDE.md` for development
- Open an issue on GitHub

---

**You're all set! Start creating tools with Bob! 🤖✨**
# 🎬 Agentic Bob - Live Demo Script

## 📋 Pre-Demo Checklist (30 minutes before)

### Environment Setup
- [ ] Clear logs: `rm logs/*.log` (or delete manually on Windows)
- [ ] Clear database: `rm db/*.db` (optional, for fresh start)
- [ ] Verify `.env` file has all API keys
- [ ] Test internet connection
- [ ] Open Discord channel (visible to audience)
- [ ] Test all API keys with quick requests

### System Check
```bash
# Test GitHub API
curl -H "Authorization: Bearer YOUR_TOKEN" https://api.github.com/repos/anthropics/anthropic-sdk-python

# Test Discord Webhook
curl -X POST YOUR_WEBHOOK_URL -H "Content-Type: application/json" -d '{"content":"Test"}'

# Test Weather API
curl "http://api.openweathermap.org/data/2.5/weather?q=San Francisco&appid=YOUR_KEY"
```

### Browser Setup
- [ ] Open `http://localhost:8000` in browser
- [ ] Zoom to 125% for better visibility
- [ ] Clear browser console
- [ ] Position Discord window next to browser

### Start Server
```bash
# Start the server
uvicorn main:app --reload

# Or with uv
uv run python main.py
```

---

## 🎭 Demo Flow (5-7 minutes)

### Opening (30 seconds)

**Script:**
> "Hi everyone! I'm going to show you Agentic Bob - an AI system that doesn't just chat, it **creates tools on the fly** to accomplish tasks. Watch as Bob analyzes requests, generates Python code, validates it for safety, and executes it in real-time."

**Action:**
- Show the clean interface
- Point out the event stream and tools panel

---

### Demo 1: GitHub to Discord (2 minutes)

**Script:**
> "Let's start with something practical. I'll ask Bob to check GitHub pull requests and send them to Discord. Bob doesn't have this tool yet, so watch as it creates one."

**Type in input:**
```
Check pull requests in anthropics/anthropic-sdk-python and send summary to Discord
```

**What to Point Out:**
1. **Planning Phase** (2-3 seconds)
   - "Bob is analyzing the request using Claude"
   - "It realizes it needs to create a new tool"

2. **Generation Phase** (3-4 seconds)
   - "Bob is writing Python code to fetch PRs and post to Discord"
   - "Notice the tool name: `github_to_discord`"

3. **Validation Phase** (1 second)
   - "Bob validates the code for safety - no eval, no file access"
   - "AST parsing ensures it's secure"

4. **Registration Phase** (1 second)
   - "Tool is added to the registry"
   - "See it appear in the tools panel →"

5. **Execution Phase** (2-3 seconds)
   - "Now Bob executes the tool"
   - "Calling GitHub API..."
   - "Posting to Discord..."

6. **Result** (immediate)
   - **Switch to Discord window**
   - "And there's the message! 🔥"
   - Show the PR summary in Discord

**Key Points:**
- Total time: ~10 seconds
- Real API calls
- Real Discord message
- Tool created from scratch

---

### Demo 2: Tool Enhancement (2 minutes)

**Script:**
> "Now let's make it more interesting. What if we want to add weather data to that message? Bob can enhance the existing tool."

**Type in input:**
```
Now include current weather in San Francisco in the Discord message
```

**What to Point Out:**
1. **Planning** (1-2 seconds)
   - "Bob recognizes it needs to modify the existing tool"
   - "Not creating from scratch - enhancing"

2. **Generation** (3-4 seconds)
   - "Bob is adding weather API integration"
   - "Combining multiple data sources"

3. **Execution** (2-3 seconds)
   - "Fetching weather data..."
   - "Posting enhanced message..."

4. **Result**
   - **Switch to Discord**
   - "Now the message includes weather! 🌤️"
   - Show the enhanced message

**Key Points:**
- Tool modification in real-time
- Multiple API calls in one tool
- Seamless enhancement

---

### Demo 3 (Optional): Offline Fallback (1-2 minutes)

**Only if time permits or if APIs fail**

**Script:**
> "What if the internet goes down? Bob can still work with local SQLite."

**Type in input:**
```
Create a simple task tracker with 3 sample tasks
```

**What to Point Out:**
- No external APIs needed
- Creates database table
- Inserts sample data
- Shows Bob's versatility

---

### Closing (30 seconds)

**Script:**
> "So what did we just see?
> 
> 1. **Dynamic Tool Generation** - Bob created tools from natural language
> 2. **Safety Validation** - Every tool is checked before execution
> 3. **Real Integration** - Actual API calls, real results
> 4. **Tool Enhancement** - Existing tools can be modified on the fly
> 
> This is the power of agentic systems - they adapt to your needs in real-time, creating the exact tools you need, when you need them."

**Final Action:**
- Show the tools panel with created tools
- Mention the code is open source
- Take questions

---

## 🎯 Key Talking Points

### Technical Highlights
- **Claude-powered planning** - Intelligent decision making
- **AST validation** - Code safety before execution
- **Thread-safe registry** - Production-ready architecture
- **WebSocket streaming** - Real-time event updates
- **Timeout protection** - No hanging operations

### Business Value
- **Rapid prototyping** - Create tools in seconds
- **No manual coding** - Natural language interface
- **Safe execution** - Validated before running
- **Extensible** - Easy to add new capabilities

### Demo Advantages
- **Visual feedback** - See every step
- **Real results** - Not mocked or simulated
- **Live coding** - Actual code generation
- **Error recovery** - Handles failures gracefully

---

## 🚨 Troubleshooting During Demo

### If GitHub API Fails
**Fallback:**
> "Let me show you the offline capability instead..."
- Switch to Demo 3 (SQLite)

### If Discord Webhook Fails
**Fallback:**
> "The tool was created successfully - let me show you the generated code..."
- Show the tool in the tools panel
- Explain what it would do

### If Tool Generation Times Out
**Fallback:**
> "Let me try a simpler request..."
- Use Demo 4 (Weather only)

### If Everything Fails
**Backup Plan:**
- Show pre-recorded video
- Walk through the architecture
- Show the code structure
- Discuss the design decisions

---

## 💡 Audience Questions (Prepare Answers)

### "How do you ensure the generated code is safe?"
**Answer:**
- AST parsing before execution
- Whitelist of allowed imports
- No eval, exec, or file system access
- Timeout enforcement
- Sandboxed execution

### "What if the LLM generates bad code?"
**Answer:**
- Validation catches syntax errors
- Retry logic (up to 3 attempts)
- Fallback to pre-built tools
- All errors are logged

### "Can it handle complex workflows?"
**Answer:**
- Yes, through multi-step planning
- Tools can call other tools
- State management between steps
- Currently focused on single-tool demos

### "What's the performance like?"
**Answer:**
- Tool generation: 3-5 seconds
- Execution: depends on API
- Total: typically under 10 seconds
- Cached for repeated use

### "Is this production-ready?"
**Answer:**
- Core architecture: Yes
- Safety features: Yes
- Monitoring: Yes (logs, database)
- Scale: Needs load testing
- Currently: Demo/prototype stage

---

## 📊 Success Metrics

**Demo is successful if:**
- ✅ Tool created in <10 seconds
- ✅ Real API call visible (Discord message)
- ✅ UI updates in real-time
- ✅ No crashes or freezes
- ✅ Audience reaction: "Wow, that's cool!"

**Bonus points if:**
- ✅ Tool enhancement works
- ✅ Multiple demos completed
- ✅ Questions answered confidently
- ✅ Code shown and explained

---

## 🎓 Post-Demo

### Share Resources
- GitHub repository link
- Documentation
- Setup instructions
- Contact information

### Follow-up
- Collect feedback
- Note questions for FAQ
- Identify improvement areas
- Plan next demo

---

**Remember:**
- **Energy is key** - Be enthusiastic!
- **Narrate everything** - Explain what's happening
- **Show, don't tell** - Let the system speak for itself
- **Have fun** - This is cool technology!

**Good luck! 🚀**
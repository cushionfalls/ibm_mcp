# 🚀 Quick Start Guide - Agentic Bob

Get up and running in 5 minutes!

---

## ✅ Prerequisites

- Python 3.11 or higher
- Gemini API key (get it from https://makersuite.google.com/app/apikey)
- (Optional) GitHub token, Discord webhook, Weather API key

---

## 📦 Installation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

Or if you're using uv:

```bash
uv pip install -r requirements.txt
```

### Step 2: Configure Environment

Your `.env` file already has the API keys! Just make sure `GEMINI_API_KEY` is set:

```bash
# Check your .env file
cat .env
```

You should see:
- ✅ GEMINI_API_KEY (Required)
- ✅ GITHUB_TOKEN (Optional but recommended)
- ✅ DISCORD_WEBHOOK_URL (Optional)
- ✅ OPENWEATHER_API_KEY (Optional)

---

## 🎬 Run the Server

```bash
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
🤖 Agentic Bob starting up...
📦 Registered tools: 0
🔑 Gemini API configured: True
🌐 Server running on http://0.0.0.0:8000
```

---

## 🌐 Open the Web Interface

Open your browser and go to:

```
http://localhost:8000
```

You should see the Agentic Bob interface with:
- 📡 Event Stream (left panel)
- 🛠️ Available Tools (right panel)
- 💬 Input area (bottom)
- 🎯 Example buttons

---

## 🎯 Try Your First Demo

### Demo 1: Simple Tool Creation

Type in the input box:
```
Get current weather in San Francisco
```

Watch Bob:
1. 🧠 Plan the task
2. ⚡ Generate a weather tool
3. ✅ Execute it
4. 📊 Show results

### Demo 2: GitHub to Discord (The Impressive One!)

Type:
```
Check pull requests in anthropics/anthropic-sdk-python and send summary to Discord
```

Watch Bob:
1. 🧠 Analyze the request
2. ⚡ Create `github_to_discord` tool
3. 🔍 Validate the code
4. ⚙️ Execute it
5. 💬 Post to Discord (check your Discord channel!)

### Demo 3: Tool Enhancement

After Demo 2, type:
```
Now include current weather in San Francisco in the message
```

Watch Bob:
1. 🧠 Recognize existing tool
2. ⚡ Enhance it with weather
3. ⚙️ Execute enhanced version
4. 💬 Post enhanced message to Discord

---

## 🐛 Troubleshooting

### Issue: "Import google.generativeai could not be resolved"

**Solution**: Install the package
```bash
pip install google-generativeai
```

### Issue: "GEMINI_API_KEY is required"

**Solution**: Check your `.env` file has the key set
```bash
# .env
GEMINI_API_KEY=your_actual_key_here
```

### Issue: "Connection refused" or "WebSocket failed"

**Solution**: Make sure the server is running
```bash
python main.py
```

### Issue: "Tool generation failed"

**Possible causes**:
1. Gemini API key invalid → Check your key
2. Rate limit exceeded → Wait a minute and try again
3. Network issues → Check your internet connection

### Issue: Discord webhook not working

**Solution**: 
1. Verify webhook URL in `.env`
2. Test with curl:
```bash
curl -X POST YOUR_WEBHOOK_URL \
  -H "Content-Type: application/json" \
  -d '{"content":"Test from Bob"}'
```

---

## 📊 What to Expect

### First Run
- ✅ Server starts
- ✅ Web UI loads
- ✅ WebSocket connects
- ✅ 0 tools registered

### After First Request
- ✅ Tool generated (~5-10 seconds)
- ✅ Tool registered
- ✅ Tool executed
- ✅ Results displayed

### Subsequent Requests
- ✅ Faster (uses existing tools)
- ✅ Can enhance existing tools
- ✅ Can create new tools as needed

---

## 🎨 UI Features

### Event Stream (Left Panel)
- Real-time updates
- Color-coded events:
  - 🟡 Planning
  - 🟣 Generating
  - 🔵 Executing
  - 🟢 Success
  - 🔴 Error

### Tools Panel (Right Panel)
- Lists all registered tools
- Shows tool descriptions
- Updates in real-time
- Click "Refresh" to reload

### Input Area
- Type your request
- Press Enter or click Send
- Loading indicator while processing

### Example Buttons
- Pre-configured demos
- Click to auto-fill input
- Great for testing

---

## 🔥 Pro Tips

### 1. Start Simple
Begin with single-API requests:
- "Get weather in London"
- "Check GitHub repo anthropics/anthropic-sdk-python"

### 2. Then Combine
Once tools are created, combine them:
- "Check PRs and send to Discord"
- "Get weather and post to Discord"

### 3. Enhance Existing
Modify tools on the fly:
- "Now add weather to the message"
- "Include more details"

### 4. Watch the Events
The event stream shows exactly what Bob is doing:
- Planning decisions
- Code generation
- Validation steps
- Execution results

### 5. Check Discord
If using Discord webhook, keep the channel open to see messages appear in real-time!

---

## 📈 Performance

### Expected Timings
- Tool generation: 5-10 seconds
- Tool execution: 1-3 seconds
- Total first request: 8-15 seconds
- Subsequent requests: 2-5 seconds

### Rate Limits
- Gemini: 60 requests/minute (free tier)
- GitHub: 60/hour (no auth), 5000/hour (with token)
- Discord: 30 requests/minute per webhook
- Weather: 60 requests/minute (free tier)

---

## 🎬 Demo Script (For Presentations)

### Setup (30 seconds)
1. Open browser to localhost:8000
2. Open Discord channel (if using)
3. Clear event stream

### Demo Flow (2-3 minutes)

**Opening**:
> "This is Bob, an AI agent that creates tools on the fly."

**Demo 1** (1 minute):
> "Let's ask Bob to check GitHub PRs and send them to Discord."

Type: `Check PRs in anthropics/anthropic-sdk-python and send to Discord`

**Point out**:
- Tool generation in real-time
- Code validation
- Discord message appearing

**Demo 2** (1 minute):
> "Now let's enhance it with weather data."

Type: `Now include weather in San Francisco`

**Point out**:
- Tool modification
- Multiple API calls
- Enhanced Discord message

**Closing**:
> "Bob adapts to your needs in real-time!"

---

## 🆘 Need Help?

1. Check the logs in terminal
2. Look at event stream for errors
3. Verify API keys in `.env`
4. Check network connectivity
5. Try the examples first

---

## 🎉 You're Ready!

The system is now fully operational. Start with the example buttons and experiment!

**Remember**: Bob learns as you use it. The more tools you create, the more capable it becomes!

---

**Happy Building! 🚀**
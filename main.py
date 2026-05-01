"""
Agentic Bob - FastAPI Server with WebSocket Support
"""
import asyncio
import json
from typing import Dict, Any
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from agent.bob import BobAgent, BobEvent
from tools.registry import registry
from config import config

# Initialize FastAPI app
app = FastAPI(
    title="Agentic Bob",
    description="Dynamic tool generation and execution system",
    version="0.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Active WebSocket connections
active_connections: list[WebSocket] = []


class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept and store new connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        """Remove connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        """Send message to all connected clients"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)


manager = ConnectionManager()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main web interface"""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"title": "Agentic Bob - Live Demo"}
    )


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "0.1.0",
        "tools_count": registry.count()
    }


@app.get("/api/tools")
async def list_tools():
    """List all registered tools"""
    tools = registry.list_all()
    return {
        "success": True,
        "count": len(tools),
        "tools": tools
    }


@app.get("/api/tools/{tool_name}")
async def get_tool(tool_name: str):
    """Get details of a specific tool"""
    tool = registry.get(tool_name)
    if tool:
        return {
            "success": True,
            "tool": tool.to_dict()
        }
    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "error": f"Tool '{tool_name}' not found"
        }
    )


@app.post("/api/chat")
async def chat(request: Request):
    """Process a chat message (REST endpoint)"""
    try:
        data = await request.json()
        user_input = data.get("message", "")
        
        if not user_input:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Message is required"
                }
            )
        
        # Create a Bob agent for this request
        async def event_handler(event: BobEvent):
            """Broadcast events to all WebSocket clients"""
            await manager.broadcast(event.to_dict())
        
        bob = BobAgent(event_callback=event_handler)
        result = await bob.process_request(user_input)
        
        return result
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket)
    
    try:
        # Send welcome message
        await websocket.send_json({
            "type": "connected",
            "data": {
                "message": "Connected to Agentic Bob",
                "tools_count": registry.count()
            }
        })
        
        # Create Bob agent with WebSocket event handler
        async def event_handler(event: BobEvent):
            """Send events to this WebSocket client"""
            try:
                await websocket.send_json(event.to_dict())
            except Exception:
                pass
        
        bob = BobAgent(event_callback=event_handler)
        
        # Listen for messages
        while True:
            try:
                data = await websocket.receive_json()
                
                if data.get("type") == "chat":
                    user_input = data.get("message", "")
                    if user_input:
                        # Process the request
                        result = await bob.process_request(user_input)
                        
                        # Send final result
                        await websocket.send_json({
                            "type": "final_result",
                            "data": result
                        })
                
                elif data.get("type") == "get_tools":
                    # Send current tools list
                    tools = registry.list_all()
                    await websocket.send_json({
                        "type": "tools_list",
                        "data": {
                            "tools": tools,
                            "count": len(tools)
                        }
                    })
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "data": {
                        "message": "Invalid JSON format"
                    }
                })
            except Exception as e:
                await websocket.send_json({
                    "type": "error",
                    "data": {
                        "message": str(e)
                    }
                })
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)


@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    print("Agentic Bob starting up...")
    print(f"Registered tools: {registry.count()}")
    print(f"Gemini API configured: {bool(config.GEMINI_API_KEY)}")
    print(f"Server running on http://{config.HOST}:{config.PORT}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("Agentic Bob shutting down...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=True,
        log_level="info"
    )

# Made with Bob

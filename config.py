import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration management for Agentic Bob"""
    
    # API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
    DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
    
    # Gemini Settings
    GEMINI_MODEL = "gemini-3-flash-preview"  # Using Gemini 1.5 Flash (fast and cost-efficient)
    GEMINI_MAX_TOKENS = 4096
    GEMINI_TEMPERATURE = 0.7
    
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
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        if not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required in .env file")
        return True

config = Config()

# Made with Bob

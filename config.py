import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration management for Agentic Bob"""
    
    # API Keys
    WATSON_API_KEY = os.getenv("WATSON_API_KEY", "")
    WATSON_URL = os.getenv("WATSON_URL", "https://api.us-south.assistant.watson.cloud.ibm.com")
    WATSON_VERSION = os.getenv("WATSON_VERSION", "2021-06-14")
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
    DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
    
    # Watson Settings
    WATSON_ASSISTANT_ID = os.getenv("WATSON_ASSISTANT_ID", "")  # You'll need to create an assistant
    WATSON_MAX_TOKENS = 4096
    WATSON_TEMPERATURE = 0.7
    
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
        if not cls.WATSON_API_KEY:
            raise ValueError("WATSON_API_KEY is required in .env file")
        if not cls.WATSON_URL:
            raise ValueError("WATSON_URL is required in .env file")
        return True

config = Config()

# Made with Bob

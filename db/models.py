"""
Database Models for Agentic Bob
"""
import sqlite3
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime
from config import config


class Database:
    """SQLite database manager"""
    
    def __init__(self, db_path: Optional[Path] = None):
        """Initialize database connection"""
        self.db_path = db_path or config.DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_schema(self):
        """Initialize database schema"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tools table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tools (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                code TEXT NOT NULL,
                parameters TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Executions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS executions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tool_name TEXT NOT NULL,
                parameters TEXT,
                result TEXT,
                status TEXT NOT NULL,
                duration_ms INTEGER,
                error TEXT,
                executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Cache table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Conversations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_input TEXT NOT NULL,
                bot_response TEXT,
                success BOOLEAN,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_tool(self, name: str, description: str, code: str, parameters: Dict[str, Any]) -> bool:
        """Save or update a tool"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO tools (name, description, code, parameters, updated_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(name) DO UPDATE SET
                    description = excluded.description,
                    code = excluded.code,
                    parameters = excluded.parameters,
                    updated_at = CURRENT_TIMESTAMP
            """, (name, description, code, json.dumps(parameters)))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving tool: {e}")
            return False
    
    def get_tool(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a tool by name"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM tools WHERE name = ?", (name,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    "id": row["id"],
                    "name": row["name"],
                    "description": row["description"],
                    "code": row["code"],
                    "parameters": json.loads(row["parameters"]) if row["parameters"] else {},
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
            return None
        except Exception as e:
            print(f"Error getting tool: {e}")
            return None
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """List all tools"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM tools ORDER BY created_at DESC")
            rows = cursor.fetchall()
            conn.close()
            
            tools = []
            for row in rows:
                tools.append({
                    "id": row["id"],
                    "name": row["name"],
                    "description": row["description"],
                    "created_at": row["created_at"]
                })
            return tools
        except Exception as e:
            print(f"Error listing tools: {e}")
            return []
    
    def save_execution(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
        result: Any,
        status: str,
        duration_ms: int,
        error: Optional[str] = None
    ) -> bool:
        """Save execution record"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO executions (tool_name, parameters, result, status, duration_ms, error)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                tool_name,
                json.dumps(parameters),
                json.dumps(result) if result else None,
                status,
                duration_ms,
                error
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving execution: {e}")
            return False
    
    def get_execution_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get execution history"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM executions 
                ORDER BY executed_at DESC 
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            conn.close()
            
            history = []
            for row in rows:
                history.append({
                    "id": row["id"],
                    "tool_name": row["tool_name"],
                    "status": row["status"],
                    "duration_ms": row["duration_ms"],
                    "executed_at": row["executed_at"],
                    "error": row["error"]
                })
            return history
        except Exception as e:
            print(f"Error getting execution history: {e}")
            return []
    
    def save_conversation(self, user_input: str, bot_response: str, success: bool) -> bool:
        """Save conversation"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO conversations (user_input, bot_response, success)
                VALUES (?, ?, ?)
            """, (user_input, bot_response, success))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving conversation: {e}")
            return False
    
    def set_cache(self, key: str, value: Any, ttl_seconds: int = 300):
        """Set cache value with TTL"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            expires_at = datetime.utcnow().timestamp() + ttl_seconds
            
            cursor.execute("""
                INSERT INTO cache (key, value, expires_at)
                VALUES (?, ?, datetime(?, 'unixepoch'))
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    expires_at = excluded.expires_at,
                    created_at = CURRENT_TIMESTAMP
            """, (key, json.dumps(value), expires_at))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error setting cache: {e}")
            return False
    
    def get_cache(self, key: str) -> Optional[Any]:
        """Get cache value if not expired"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT value FROM cache 
                WHERE key = ? AND expires_at > CURRENT_TIMESTAMP
            """, (key,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return json.loads(row["value"])
            return None
        except Exception as e:
            print(f"Error getting cache: {e}")
            return None
    
    def clear_expired_cache(self):
        """Clear expired cache entries"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM cache WHERE expires_at <= CURRENT_TIMESTAMP")
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error clearing cache: {e}")
            return False


# Global database instance
db = Database()

# Made with Bob

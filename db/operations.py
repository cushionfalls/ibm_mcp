"""
Database Operations - Helper functions for common database tasks
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from db.models import db


def log_tool_creation(name: str, description: str, code: str, parameters: Dict[str, Any]) -> bool:
    """Log tool creation to database"""
    return db.save_tool(name, description, code, parameters)


def log_execution(
    tool_name: str,
    parameters: Dict[str, Any],
    result: Any,
    success: bool,
    duration_ms: int,
    error: Optional[str] = None
) -> bool:
    """Log tool execution to database"""
    status = "success" if success else "error"
    return db.save_execution(tool_name, parameters, result, status, duration_ms, error)


def get_tool_stats(tool_name: str) -> Dict[str, Any]:
    """Get statistics for a specific tool"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Get execution count
    cursor.execute("""
        SELECT 
            COUNT(*) as total_executions,
            SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as successful,
            SUM(CASE WHEN status = 'error' THEN 1 ELSE 0 END) as failed,
            AVG(duration_ms) as avg_duration,
            MIN(duration_ms) as min_duration,
            MAX(duration_ms) as max_duration
        FROM executions
        WHERE tool_name = ?
    """, (tool_name,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "tool_name": tool_name,
            "total_executions": row["total_executions"] or 0,
            "successful": row["successful"] or 0,
            "failed": row["failed"] or 0,
            "avg_duration_ms": round(row["avg_duration"] or 0, 2),
            "min_duration_ms": row["min_duration"] or 0,
            "max_duration_ms": row["max_duration"] or 0,
            "success_rate": round((row["successful"] or 0) / max(row["total_executions"] or 1, 1) * 100, 2)
        }
    
    return {
        "tool_name": tool_name,
        "total_executions": 0,
        "successful": 0,
        "failed": 0,
        "avg_duration_ms": 0,
        "min_duration_ms": 0,
        "max_duration_ms": 0,
        "success_rate": 0
    }


def get_recent_executions(limit: int = 20) -> List[Dict[str, Any]]:
    """Get recent executions"""
    return db.get_execution_history(limit)


def get_all_tool_stats() -> List[Dict[str, Any]]:
    """Get statistics for all tools"""
    tools = db.list_tools()
    stats = []
    
    for tool in tools:
        tool_stats = get_tool_stats(tool["name"])
        stats.append(tool_stats)
    
    return stats


def cache_api_response(api_name: str, key: str, response: Any, ttl_seconds: int = 300) -> bool:
    """Cache API response"""
    cache_key = f"{api_name}:{key}"
    return db.set_cache(cache_key, response, ttl_seconds)


def get_cached_api_response(api_name: str, key: str) -> Optional[Any]:
    """Get cached API response"""
    cache_key = f"{api_name}:{key}"
    return db.get_cache(cache_key)


def cleanup_old_data(days: int = 30) -> Dict[str, int]:
    """Clean up old data from database"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cutoff_date = (datetime.utcnow() - timedelta(days=days)).isoformat()
    
    # Delete old executions
    cursor.execute("""
        DELETE FROM executions 
        WHERE executed_at < ?
    """, (cutoff_date,))
    executions_deleted = cursor.rowcount
    
    # Delete old conversations
    cursor.execute("""
        DELETE FROM conversations 
        WHERE created_at < ?
    """, (cutoff_date,))
    conversations_deleted = cursor.rowcount
    
    # Clear expired cache
    db.clear_expired_cache()
    
    conn.commit()
    conn.close()
    
    return {
        "executions_deleted": executions_deleted,
        "conversations_deleted": conversations_deleted
    }


def export_tool_code(tool_name: str) -> Optional[str]:
    """Export tool code"""
    tool = db.get_tool(tool_name)
    if tool:
        return tool["code"]
    return None


def get_dashboard_stats() -> Dict[str, Any]:
    """Get dashboard statistics"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Total tools
    cursor.execute("SELECT COUNT(*) as count FROM tools")
    total_tools = cursor.fetchone()["count"]
    
    # Total executions
    cursor.execute("SELECT COUNT(*) as count FROM executions")
    total_executions = cursor.fetchone()["count"]
    
    # Success rate
    cursor.execute("""
        SELECT 
            SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as success_rate
        FROM executions
    """)
    success_rate = cursor.fetchone()["success_rate"] or 0
    
    # Average execution time
    cursor.execute("SELECT AVG(duration_ms) as avg_duration FROM executions")
    avg_duration = cursor.fetchone()["avg_duration"] or 0
    
    # Most used tool
    cursor.execute("""
        SELECT tool_name, COUNT(*) as count 
        FROM executions 
        GROUP BY tool_name 
        ORDER BY count DESC 
        LIMIT 1
    """)
    most_used = cursor.fetchone()
    most_used_tool = most_used["tool_name"] if most_used else "None"
    
    conn.close()
    
    return {
        "total_tools": total_tools,
        "total_executions": total_executions,
        "success_rate": round(success_rate, 2),
        "avg_duration_ms": round(avg_duration, 2),
        "most_used_tool": most_used_tool
    }

# Made with Bob

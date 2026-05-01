"""
Discord Webhook Integration Tools
"""
import requests
from typing import Dict, Any, Optional, List


def send_message(webhook_url: str, content: str) -> Dict[str, Any]:
    """
    Send a message to Discord via webhook
    
    Args:
        webhook_url: Discord webhook URL
        content: Message content
        
    Returns:
        Dictionary with status and data
    """
    try:
        # Validate webhook URL
        if not webhook_url or not webhook_url.startswith("https://discord"):
            return {
                "status": "error",
                "data": None,
                "error": "Invalid Discord webhook URL"
            }
        
        # Prepare payload
        payload = {
            "content": content[:2000]  # Discord limit
        }
        
        # Send request
        response = requests.post(webhook_url, json=payload, timeout=10)
        response.raise_for_status()
        
        return {
            "status": "success",
            "data": {
                "message": "Message sent successfully",
                "content_length": len(content)
            }
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Discord API error: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Unexpected error: {str(e)}"
        }


def send_embed(
    webhook_url: str,
    title: str,
    description: str,
    color: Optional[int] = None,
    fields: Optional[List[Dict[str, str]]] = None
) -> Dict[str, Any]:
    """
    Send an embed message to Discord
    
    Args:
        webhook_url: Discord webhook URL
        title: Embed title
        description: Embed description
        color: Embed color (decimal)
        fields: List of field dictionaries with 'name' and 'value'
        
    Returns:
        Dictionary with status and data
    """
    try:
        # Validate webhook URL
        if not webhook_url or not webhook_url.startswith("https://discord"):
            return {
                "status": "error",
                "data": None,
                "error": "Invalid Discord webhook URL"
            }
        
        # Build embed
        embed = {
            "title": title[:256],  # Discord limit
            "description": description[:4096],  # Discord limit
        }
        
        if color:
            embed["color"] = color
        
        if fields:
            embed["fields"] = [
                {
                    "name": field.get("name", "")[:256],
                    "value": field.get("value", "")[:1024],
                    "inline": field.get("inline", False)
                }
                for field in fields[:25]  # Discord limit
            ]
        
        # Prepare payload
        payload = {
            "embeds": [embed]
        }
        
        # Send request
        response = requests.post(webhook_url, json=payload, timeout=10)
        response.raise_for_status()
        
        return {
            "status": "success",
            "data": {
                "message": "Embed sent successfully",
                "title": title
            }
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Discord API error: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Unexpected error: {str(e)}"
        }


def send_formatted_message(
    webhook_url: str,
    title: str,
    items: List[str],
    footer: Optional[str] = None
) -> Dict[str, Any]:
    """
    Send a formatted message with a list of items
    
    Args:
        webhook_url: Discord webhook URL
        title: Message title
        items: List of items to display
        footer: Optional footer text
        
    Returns:
        Dictionary with status and data
    """
    try:
        # Build content
        content = f"**{title}**\n\n"
        
        for i, item in enumerate(items[:20], 1):  # Limit to 20 items
            content += f"{i}. {item}\n"
        
        if footer:
            content += f"\n_{footer}_"
        
        # Send message
        return send_message(webhook_url, content)
        
    except Exception as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Unexpected error: {str(e)}"
        }

# Made with Bob

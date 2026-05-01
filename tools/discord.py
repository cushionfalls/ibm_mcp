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
        if not webhook_url or not (webhook_url.startswith("https://discord.com") or webhook_url.startswith("https://discordapp.com")):
            return {
                "status": "error",
                "data": None,
                "error": "Invalid Discord webhook URL. Must start with https://discord.com or https://discordapp.com"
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
        if not webhook_url or not (webhook_url.startswith("https://discord.com") or webhook_url.startswith("https://discordapp.com")):
            return {
                "status": "error",
                "data": None,
                "error": "Invalid Discord webhook URL. Must start with https://discord.com or https://discordapp.com"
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


def send_weather_embed(
    webhook_url: str,
    weather_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Send weather information as a formatted Discord embed
    
    Args:
        webhook_url: Discord webhook URL
        weather_data: Weather data dictionary from get_current_weather
        
    Returns:
        Dictionary with status and data
    """
    try:
        # Check if weather data is valid
        if not weather_data or weather_data.get("status") != "success":
            return {
                "status": "error",
                "data": None,
                "error": "Invalid weather data provided"
            }
        
        data = weather_data["data"]
        
        # Create embed fields
        fields = [
            {
                "name": "🌡️ Temperature",
                "value": f"{data['temperature']}{data['units']}",
                "inline": True
            },
            {
                "name": "🤔 Feels Like",
                "value": f"{data['feels_like']}{data['units']}",
                "inline": True
            },
            {
                "name": "💧 Humidity",
                "value": f"{data['humidity']}%",
                "inline": True
            },
            {
                "name": "🌬️ Wind Speed",
                "value": f"{data['wind_speed']} m/s",
                "inline": True
            },
            {
                "name": "🔽 Pressure",
                "value": f"{data['pressure']} hPa",
                "inline": True
            }
        ]
        
        # Determine color based on temperature (in Celsius)
        temp = data['temperature']
        if data['units'] == '°F':
            temp = (temp - 32) * 5/9  # Convert to Celsius for color logic
        
        if temp < 0:
            color = 0x5DADE2  # Light blue for freezing
        elif temp < 10:
            color = 0x3498DB  # Blue for cold
        elif temp < 20:
            color = 0x52BE80  # Green for mild
        elif temp < 30:
            color = 0xF39C12  # Orange for warm
        else:
            color = 0xE74C3C  # Red for hot
        
        # Send embed
        return send_embed(
            webhook_url=webhook_url,
            title=f"🌤️ Weather in {data['city']}, {data['country']}",
            description=f"**{data['description'].title()}**",
            color=color,
            fields=fields
        )
        
    except Exception as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Error formatting weather embed: {str(e)}"
        }

# Made with Bob

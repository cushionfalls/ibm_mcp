"""
Weather API Integration Tools
"""
import requests
from typing import Dict, Any, Optional
from datetime import datetime


def get_current_weather(city: str, api_key: str, units: str = "metric") -> Dict[str, Any]:
    """
    Get current weather for a city
    
    Args:
        city: City name
        api_key: OpenWeatherMap API key
        units: Temperature units - "metric" (Celsius) or "imperial" (Fahrenheit)
        
    Returns:
        Dictionary with status and data
    """
    try:
        url = "http://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": city,
            "appid": api_key,
            "units": units
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Format weather data
        weather_data = {
            "city": data["name"],
            "country": data["sys"]["country"],
            "temperature": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "description": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"],
            "units": "°C" if units == "metric" else "°F",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return {
            "status": "success",
            "data": weather_data
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Weather API error: {str(e)}"
        }
    except KeyError as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Invalid API response: missing {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Unexpected error: {str(e)}"
        }


def get_forecast(city: str, api_key: str, units: str = "metric", days: int = 5) -> Dict[str, Any]:
    """
    Get weather forecast for a city
    
    Args:
        city: City name
        api_key: OpenWeatherMap API key
        units: Temperature units - "metric" or "imperial"
        days: Number of days (max 5 for free tier)
        
    Returns:
        Dictionary with status and data
    """
    try:
        url = "http://api.openweathermap.org/data/2.5/forecast"
        params = {
            "q": city,
            "appid": api_key,
            "units": units,
            "cnt": min(days * 8, 40)  # 8 forecasts per day, max 40
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # Format forecast data
        forecasts = []
        for item in data["list"]:
            forecasts.append({
                "datetime": item["dt_txt"],
                "temperature": item["main"]["temp"],
                "description": item["weather"][0]["description"],
                "humidity": item["main"]["humidity"],
                "wind_speed": item["wind"]["speed"]
            })
        
        forecast_data = {
            "city": data["city"]["name"],
            "country": data["city"]["country"],
            "forecasts": forecasts,
            "units": "°C" if units == "metric" else "°F",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return {
            "status": "success",
            "data": forecast_data
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Weather API error: {str(e)}"
        }
    except KeyError as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Invalid API response: missing {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "data": None,
            "error": f"Unexpected error: {str(e)}"
        }


def format_weather_summary(weather_data: Dict[str, Any]) -> str:
    """
    Format weather data into a readable summary
    
    Args:
        weather_data: Weather data dictionary
        
    Returns:
        Formatted string
    """
    try:
        if weather_data.get("status") != "success":
            return "Weather data unavailable"
        
        data = weather_data["data"]
        
        summary = f"""🌤️ Weather in {data['city']}, {data['country']}
Temperature: {data['temperature']}{data['units']}
Feels like: {data['feels_like']}{data['units']}
Conditions: {data['description'].title()}
Humidity: {data['humidity']}%
Wind: {data['wind_speed']} m/s"""
        
        return summary
        
    except Exception as e:
        return f"Error formatting weather: {str(e)}"

# Made with Bob

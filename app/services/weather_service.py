"""Weather Service using Open-Meteo API (FREE - No API key needed!)"""
import requests
import logging

logger = logging.getLogger(__name__)


class WeatherService:
    """Handle weather data using FREE Open-Meteo API"""
    
    BASE_URL = "https://api.open-meteo.com/v1/forecast"
    GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
    
    def get_coordinates(self, location: str) -> tuple:
        """
        Get coordinates from location name using Open-Meteo Geocoding
        
        Args:
            location: Location name (e.g., "Harare, Zimbabwe")
            
        Returns:
            Tuple of (latitude, longitude)
        """
        try:
            response = requests.get(
                self.GEOCODING_URL,
                params={
                    "name": location,
                    "count": 1,
                    "language": "en",
                    "format": "json"
                },
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("results"):
                    result = data["results"][0]
                    return (result["latitude"], result["longitude"])
            
            # Default Zimbabwe coordinates if not found
            logger.warning(f"Could not find coordinates for {location}, using Zimbabwe default")
            return (-17.8252, 31.0335)
            
        except Exception as e:
            logger.error(f"Error getting coordinates: {str(e)}")
            return (-17.8252, 31.0335)
    
    def get_current_weather(self, latitude: float, longitude: float) -> dict:
        """
        Get current weather for a location - COMPLETELY FREE!
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            
        Returns:
            Weather data
        """
        try:
            response = requests.get(
                self.BASE_URL,
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,precipitation",
                    "timezone": "Africa/Harare"
                },
                timeout=5
            )
            
            if response.status_code != 200:
                raise Exception(f"API returned status {response.status_code}")
            
            data = response.json()
            current = data.get("current", {})
            
            # Convert weather code to description
            weather_desc = self._get_weather_description(current.get("weather_code", 0))
            
            return {
                "temperature": current.get("temperature_2m"),
                "humidity": current.get("relative_humidity_2m"),
                "description": weather_desc,
                "wind_speed": current.get("wind_speed_10m"),
                "rainfall": current.get("precipitation", 0)
            }
            
        except Exception as e:
            logger.error(f"Error fetching weather: {str(e)}")
            return {}
    
    def get_weather_forecast(self, latitude: float, longitude: float, days: int = 5) -> list:
        """
        Get weather forecast for upcoming days - COMPLETELY FREE!
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            days: Number of days to forecast
            
        Returns:
            List of forecast data
        """
        try:
            response = requests.get(
                self.BASE_URL,
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
                    "timezone": "Africa/Harare",
                    "forecast_days": days
                },
                timeout=5
            )
            
            if response.status_code != 200:
                raise Exception(f"API returned status {response.status_code}")
            
            data = response.json()
            daily = data.get("daily", {})
            
            forecasts = []
            for i in range(min(days, len(daily.get("time", [])))):
                weather_code = daily["weather_code"][i] if i < len(daily["weather_code"]) else 0
                forecasts.append({
                    "date": daily["time"][i],
                    "temp_max": daily["temperature_2m_max"][i],
                    "temp_min": daily["temperature_2m_min"][i],
                    "description": self._get_weather_description(weather_code),
                    "rainfall": daily["precipitation_sum"][i] if i < len(daily["precipitation_sum"]) else 0,
                    "wind_speed": daily["wind_speed_10m_max"][i] if i < len(daily["wind_speed_10m_max"]) else 0
                })
            
            return forecasts
            
        except Exception as e:
            logger.error(f"Error fetching forecast: {str(e)}")
            return []
    
    def get_crop_recommendations(self, weather_data: dict, crops: list) -> list:
        """
        Get crop-specific recommendations based on weather
        
        Args:
            weather_data: Current weather data
            crops: List of crops farmer is growing
            
        Returns:
            List of recommendations
        """
        recommendations = []
        temp = weather_data.get("temperature", 0)
        humidity = weather_data.get("humidity", 0)
        rainfall = weather_data.get("rainfall", 0)
        description = weather_data.get("description", "").lower()
        
        # Basic crop recommendations
        crop_conditions = {
            "rice": {"temp_range": (20, 32), "humidity_range": (70, 100), "likes_rain": True},
            "wheat": {"temp_range": (15, 25), "humidity_range": (40, 70), "likes_rain": False},
            "maize": {"temp_range": (18, 30), "humidity_range": (50, 80), "likes_rain": True},
            "corn": {"temp_range": (18, 30), "humidity_range": (50, 80), "likes_rain": True},
            "tomato": {"temp_range": (20, 30), "humidity_range": (50, 80), "likes_rain": False},
            "onion": {"temp_range": (15, 25), "humidity_range": (60, 80), "likes_rain": False},
            "potato": {"temp_range": (15, 25), "humidity_range": (70, 90), "likes_rain": False},
        }
        
        for crop in crops:
            crop_lower = crop.lower().strip()
            if crop_lower in crop_conditions:
                conditions = crop_conditions[crop_lower]
                temp_min, temp_max = conditions["temp_range"]
                
                if not (temp_min <= temp <= temp_max):
                    recommendations.append(f"⚠️ {crop}: Temperature {temp}°C is outside optimal range ({temp_min}-{temp_max}°C)")
                else:
                    recommendations.append(f"✓ {crop}: Good conditions for growth")
                
                # Add rain advice
                if rainfall > 0 and conditions["likes_rain"]:
                    recommendations.append(f"🌧️ {crop}: Good rain for watering. Water conservation!")
                elif rainfall == 0 and conditions["likes_rain"]:
                    recommendations.append(f"💧 {crop}: No rain expected. Water regularly!")
        
        return recommendations
    
    @staticmethod
    def _get_weather_description(code: int) -> str:
        """Convert WMO weather code to description"""
        descriptions = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Foggy",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snow",
            73: "Moderate snow",
            75: "Heavy snow",
            80: "Slight rain showers",
            81: "Moderate rain showers",
            82: "Violent rain showers",
            85: "Slight snow showers",
            86: "Heavy snow showers",
            95: "Thunderstorm",
            96: "Thunderstorm with slight hail",
            99: "Thunderstorm with heavy hail",
        }
        return descriptions.get(code, "Unknown")


# Global weather service instance
weather_service = WeatherService()


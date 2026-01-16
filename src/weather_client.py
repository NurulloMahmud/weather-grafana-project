"""
Weather Client - Fetches weather data from Open-Meteo API
"""
import requests
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from config import (
    City,
    OPEN_METEO_BASE_URL,
    WEATHER_PARAMS,
    WMO_WEATHER_CODES,
)


@dataclass
class WeatherReading:
    """Represents a single weather reading with all measurements"""
    timestamp: datetime
    city: str
    country: str
    latitude: float
    longitude: float
    
    # Raw measurements
    temperature_c: float
    humidity_percent: float
    apparent_temperature_c: float
    precipitation_probability: float
    precipitation_mm: float
    weather_code: int
    pressure_hpa: float
    cloud_cover_percent: float
    wind_speed_kmh: float
    wind_direction_deg: float
    uv_index: float
    
    # Enriched fields
    weather_description: str
    comfort_level: str
    wind_direction_cardinal: str
    precipitation_risk: str
    uv_risk_level: str
    is_daytime: bool


class WeatherClient:
    """Client for fetching weather data from Open-Meteo API"""
    
    def __init__(self):
        self.base_url = OPEN_METEO_BASE_URL
        self.session = requests.Session()
    
    def fetch_weather_for_city(self, city: City) -> Optional[List[WeatherReading]]:
        """
        Fetch current and forecast weather data for a single city.
        Returns a list of WeatherReading objects (one per hour).
        """
        params = {
            "latitude": city.latitude,
            "longitude": city.longitude,
            "hourly": ",".join(WEATHER_PARAMS),
            "timezone": "auto",
            "forecast_days": 1,  # data for today
        }
        
        try:
            response = self.session.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            return self._parse_response(data, city)
            
        except requests.RequestException as e:
            print(f"Error fetching weather for {city.name}: {e}")
            return None
    
    def fetch_weather_for_cities(self, cities: List[City]) -> List[WeatherReading]:
        """Fetch weather data for multiple cities"""
        all_readings = []
        
        for city in cities:
            readings = self.fetch_weather_for_city(city)
            if readings:
                all_readings.extend(readings)
                print(f"• Fetched {len(readings)} readings for {city.name}")
            else:
                print(f"• Failed to fetch data for {city.name}")
        
        return all_readings
    
    def _parse_response(self, data: Dict[str, Any], city: City) -> List[WeatherReading]:
        """Parse API response and create WeatherReading objects"""
        readings = []
        hourly = data.get("hourly", {})
        
        timestamps = hourly.get("time", [])
        
        for i, ts in enumerate(timestamps):
            try:
                timestamp = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc)
                
                temperature = self._safe_get(hourly, "temperature_2m", i, 0.0)
                humidity = self._safe_get(hourly, "relative_humidity_2m", i, 0.0)
                apparent_temp = self._safe_get(hourly, "apparent_temperature", i, temperature)
                precip_prob = self._safe_get(hourly, "precipitation_probability", i, 0.0)
                precipitation = self._safe_get(hourly, "precipitation", i, 0.0)
                weather_code = int(self._safe_get(hourly, "weather_code", i, 0))
                pressure = self._safe_get(hourly, "pressure_msl", i, 1013.25)
                cloud_cover = self._safe_get(hourly, "cloud_cover", i, 0.0)
                wind_speed = self._safe_get(hourly, "wind_speed_10m", i, 0.0)
                wind_direction = self._safe_get(hourly, "wind_direction_10m", i, 0.0)
                uv_index = self._safe_get(hourly, "uv_index", i, 0.0)
                
                # Create enriched reading
                reading = WeatherReading(
                    timestamp=timestamp,
                    city=city.name,
                    country=city.country,
                    latitude=city.latitude,
                    longitude=city.longitude,
                    temperature_c=temperature,
                    humidity_percent=humidity,
                    apparent_temperature_c=apparent_temp,
                    precipitation_probability=precip_prob,
                    precipitation_mm=precipitation,
                    weather_code=weather_code,
                    pressure_hpa=pressure,
                    cloud_cover_percent=cloud_cover,
                    wind_speed_kmh=wind_speed,
                    wind_direction_deg=wind_direction,
                    uv_index=uv_index,
                    weather_description=self._get_weather_description(weather_code),
                    comfort_level=self._calculate_comfort_level(temperature, humidity),
                    wind_direction_cardinal=self._get_cardinal_direction(wind_direction),
                    precipitation_risk=self._calculate_precipitation_risk(precip_prob),
                    uv_risk_level=self._calculate_uv_risk(uv_index),
                    is_daytime=self._is_daytime(timestamp),
                )
                
                readings.append(reading)
                
            except (ValueError, TypeError) as e:
                print(f"Error parsing reading at index {i}: {e}")
                continue
        
        return readings
    
    @staticmethod
    def _safe_get(data: Dict, key: str, index: int, default: float) -> float:
        """Safely get a value from the hourly data array"""
        values = data.get(key, [])
        if index < len(values) and values[index] is not None:
            return float(values[index])
        return default
    
    @staticmethod
    def _get_weather_description(code: int) -> str:
        """Convert WMO weather code to human-readable description"""
        return WMO_WEATHER_CODES.get(code, "Unknown")
    
    @staticmethod
    def _calculate_comfort_level(temperature: float, humidity: float) -> str:
        """
        Calculate comfort level based on temperature and humidity.
        Using a simplified heat index approach.
        """
        
        if temperature > 26:
            adjustment = (humidity - 50) * 0.1
            effective_temp = temperature + adjustment
        else:
            effective_temp = temperature
        
        if effective_temp < 0:
            return "Freezing"
        elif effective_temp < 10:
            return "Cold"
        elif effective_temp < 18:
            return "Cool"
        elif effective_temp < 24:
            return "Comfortable"
        elif effective_temp < 30:
            return "Warm"
        elif effective_temp < 35:
            return "Hot"
        else:
            return "Extreme Heat"
    
    @staticmethod
    def _get_cardinal_direction(degrees: float) -> str:
        """Convert wind direction degrees to cardinal direction"""
        directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                      "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
        index = round(degrees / 22.5) % 16
        return directions[index]
    
    @staticmethod
    def _calculate_precipitation_risk(probability: float) -> str:
        """Categorize precipitation risk"""
        if probability < 20:
            return "None"
        elif probability < 40:
            return "Low"
        elif probability < 60:
            return "Medium"
        elif probability < 80:
            return "High"
        else:
            return "Very High"
    
    @staticmethod
    def _calculate_uv_risk(uv_index: float) -> str:
        """Categorize UV risk level according to WHO guidelines"""
        if uv_index < 3:
            return "Low"
        elif uv_index < 6:
            return "Moderate"
        elif uv_index < 8:
            return "High"
        elif uv_index < 11:
            return "Very High"
        else:
            return "Extreme"
    
    @staticmethod
    def _is_daytime(timestamp: datetime) -> bool:
        """Simple daytime check (6 AM to 6 PM)"""
        hour = timestamp.hour
        return 6 <= hour < 18



if __name__ == "__main__":
    from config import CITIES
    
    client = WeatherClient()
    readings = client.fetch_weather_for_cities(CITIES[:2])  # Test with 2 cities
    
    print(f"\nTotal readings: {len(readings)}")
    if readings:
        r = readings[0]
        print(f"\nSample reading for {r.city}:")
        print(f"  Temperature: {r.temperature_c}°C (feels like {r.apparent_temperature_c}°C)")
        print(f"  Comfort: {r.comfort_level}")
        print(f"  Weather: {r.weather_description}")
        print(f"  Wind: {r.wind_speed_kmh} km/h {r.wind_direction_cardinal}")

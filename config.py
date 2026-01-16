import os
from dataclasses import dataclass
from typing import List, Tuple
from dotenv import load_dotenv

load_dotenv()

@dataclass
class City:
    """Represents a city with its coordinates"""
    name: str
    country: str
    latitude: float
    longitude: float


INFLUXDB_URL = os.getenv("INFLUXDB_URL", "https://us-east-1-1.aws.cloud2.influxdata.com")
INFLUXDB_TOKEN = os.getenv("INFLUXDB_TOKEN", "")
INFLUXDB_ORG = os.getenv("INFLUXDB_ORG", "")
INFLUXDB_BUCKET = os.getenv("INFLUXDB_BUCKET", "weather_data")


CITIES: List[City] = [
    City("Tashkent", "Uzbekistan", 41.3111, 69.2797),
    City("London", "United Kingdom", 51.5074, -0.1278),
    City("New York", "United States", 40.7128, -74.0060),
    City("Tokyo", "Japan", 35.6762, 139.6503),
    City("Dubai", "UAE", 25.2048, 55.2708),
    City("Singapore", "Singapore", 1.3521, 103.8198),
]


OPEN_METEO_BASE_URL = "https://api.open-meteo.com/v1/forecast"

# Weather parameters to fetch (hourly data)
WEATHER_PARAMS = [
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "precipitation_probability",
    "precipitation",
    "weather_code",
    "pressure_msl",
    "cloud_cover",
    "wind_speed_10m",
    "wind_direction_10m",
    "uv_index",
]


WMO_WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}

FETCH_INTERVAL_MINUTES = 30  # How often to fetch new data

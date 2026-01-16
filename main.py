import sys
import os
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.weather_client import WeatherClient
from src.influx_client import InfluxDBWeatherWriter
from config import CITIES


def main():
    """Main function to fetch weather data and write to InfluxDB"""
    
    print("=" * 60)
    print(f"Weather Data Pipeline - {datetime.now(timezone.utc).isoformat()}")
    print("=" * 60)
    
    print("\n   Initializing clients...")
    weather_client = WeatherClient()
    influx_writer = InfluxDBWeatherWriter()
    
    print("\n   Connecting to InfluxDB...")
    if not influx_writer.connect():
        print("ERROR: Could not connect to InfluxDB. Exiting.")
        sys.exit(1)
    
    try:
        print(f"\n   Fetching weather data for {len(CITIES)} cities...")
        readings = weather_client.fetch_weather_for_cities(CITIES)
        
        if not readings:
            print("WARNING: No weather data fetched. Exiting.")
            sys.exit(1)
        
        print(f"\nTotal readings fetched: {len(readings)}")
        
        now = datetime.now(timezone.utc)
        recent_readings = [
            r for r in readings 
            if (now - r.timestamp).total_seconds() < 7200  # 2 hours
        ]
        
        print(f"Recent readings (last 2 hours): {len(recent_readings)}")
        
        print(f"\n    Writing {len(recent_readings)} readings to InfluxDB...")
        written = influx_writer.write_readings(recent_readings)
        
        # Summary
        print("\n" + "=" * 60)
        print("PIPELINE SUMMARY")
        print("=" * 60)
        print(f"  Cities processed:    {len(CITIES)}")
        print(f"  Total readings:      {len(readings)}")
        print(f"  Recent readings:     {len(recent_readings)}")
        print(f"  Written to InfluxDB: {written}")
        print(f"  Timestamp:           {now.isoformat()}")
        print("=" * 60)
        
        # Print sample data
        if recent_readings:
            print("\nSample readings written:")
            for city in set(r.city for r in recent_readings[:6]):
                city_reading = next(r for r in recent_readings if r.city == city)
                print(f"  • {city}: {city_reading.temperature_c}°C, "
                      f"{city_reading.weather_description}, "
                      f"Humidity: {city_reading.humidity_percent}%")
        
        return 0
        
    finally:
        influx_writer.close()


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)

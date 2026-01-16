"""
InfluxDB Client - Writes weather data to InfluxDB Cloud
"""
from datetime import datetime, timezone
from typing import List, Optional
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

from config import (
    INFLUXDB_URL,
    INFLUXDB_TOKEN,
    INFLUXDB_ORG,
    INFLUXDB_BUCKET,
)

import sys
sys.path.append('..')
from src.weather_client import WeatherReading


class InfluxDBWeatherWriter:
    """Client for writing weather data to InfluxDB"""
    
    def __init__(
        self,
        url: str = INFLUXDB_URL,
        token: str = INFLUXDB_TOKEN,
        org: str = INFLUXDB_ORG,
        bucket: str = INFLUXDB_BUCKET,
    ):
        self.url = url
        self.token = token
        self.org = org
        self.bucket = bucket
        self.client: Optional[InfluxDBClient] = None
        self.write_api = None
    
    def connect(self) -> bool:
        """Establish connection to InfluxDB"""
        try:
            self.client = InfluxDBClient(
                url=self.url,
                token=self.token,
                org=self.org,
            )
            self.write_api = self.client.write_api(write_options=SYNCHRONOUS)
            
            buckets_api = self.client.buckets_api()
            buckets = buckets_api.find_buckets().buckets
            bucket_names = [b.name for b in buckets]
            
            if self.bucket in bucket_names:
                print(f"    Connected to InfluxDB at {self.url}")
                print(f"    Bucket '{self.bucket}' found")
                return True
            else:
                print(f"    Bucket '{self.bucket}' not found. Available: {bucket_names}")
                return False
                
        except Exception as e:
            print(f"    Failed to connect to InfluxDB: {e}")
            return False
    
    def close(self):
        """Close the InfluxDB connection"""
        if self.client:
            self.client.close()
            print("InfluxDB connection closed")
    
    def write_readings(self, readings: List[WeatherReading]) -> int:
        """
        Write multiple weather readings to InfluxDB.
        Returns the number of successfully written points.
        """
        if not self.write_api:
            print("Error: Not connected to InfluxDB")
            return 0
        
        points = []
        for reading in readings:
            point = self._reading_to_point(reading)
            points.append(point)
        
        try:
            self.write_api.write(bucket=self.bucket, org=self.org, record=points)
            print(f"• Wrote {len(points)} data points to InfluxDB")
            return len(points)
        except Exception as e:
            print(f"• Error writing to InfluxDB: {e}")
            return 0
    
    def write_single_reading(self, reading: WeatherReading) -> bool:
        """Write a single weather reading to InfluxDB"""
        if not self.write_api:
            print("Error: Not connected to InfluxDB")
            return False
        
        point = self._reading_to_point(reading)
        
        try:
            self.write_api.write(bucket=self.bucket, org=self.org, record=point)
            return True
        except Exception as e:
            print(f"✗ Error writing to InfluxDB: {e}")
            return False
    
    def _reading_to_point(self, reading: WeatherReading) -> Point:
        """
        Convert a WeatherReading to an InfluxDB Point.
        
        Structure:
        - Measurement: "weather"
        - Tags: city, country, comfort_level, weather_description (for filtering)
        - Fields: all numeric measurements and enriched data
        - Timestamp: reading timestamp
        """
        point = (
            Point("weather")
            # tags
            .tag("city", reading.city)
            .tag("country", reading.country)
            .tag("comfort_level", reading.comfort_level)
            .tag("weather_condition", reading.weather_description)
            .tag("precipitation_risk", reading.precipitation_risk)
            .tag("uv_risk", reading.uv_risk_level)
            .tag("wind_direction", reading.wind_direction_cardinal)
            .tag("is_daytime", str(reading.is_daytime).lower())
            
            # fields
            .field("temperature_c", float(reading.temperature_c))
            .field("feels_like_c", float(reading.apparent_temperature_c))
            .field("humidity_percent", float(reading.humidity_percent))
            .field("precipitation_probability", float(reading.precipitation_probability))
            .field("precipitation_mm", float(reading.precipitation_mm))
            .field("pressure_hpa", float(reading.pressure_hpa))
            .field("cloud_cover_percent", float(reading.cloud_cover_percent))
            .field("wind_speed_kmh", float(reading.wind_speed_kmh))
            .field("wind_direction_deg", float(reading.wind_direction_deg))
            .field("uv_index", float(reading.uv_index))
            .field("weather_code", reading.weather_code)
            
            # calculated fields
            .field("temp_humidity_index", float(reading.temperature_c + (reading.humidity_percent * 0.1)))
            
            .time(reading.timestamp, WritePrecision.S)
        )
        
        return point
    
    def query_latest_readings(self, limit: int = 10) -> List[dict]:
        """Query the latest weather readings for verification"""
        if not self.client:
            print("Error: Not connected to InfluxDB")
            return []
        
        query_api = self.client.query_api()
        
        query = f'''
        from(bucket: "{self.bucket}")
            |> range(start: -24h)
            |> filter(fn: (r) => r._measurement == "weather")
            |> filter(fn: (r) => r._field == "temperature_c")
            |> group(columns: ["city"])
            |> last()
            |> limit(n: {limit})
        '''
        
        try:
            tables = query_api.query(query, org=self.org)
            results = []
            
            for table in tables:
                for record in table.records:
                    results.append({
                        "city": record.values.get("city"),
                        "temperature": record.get_value(),
                        "time": record.get_time(),
                    })
            
            return results
        except Exception as e:
            print(f"Error querying InfluxDB: {e}")
            return []


if __name__ == "__main__":
    from weather_client import WeatherClient, WeatherReading
    from config import CITIES
    from datetime import datetime, timezone
    
    test_reading = WeatherReading(
        timestamp=datetime.now(timezone.utc),
        city="Test City",
        country="Test Country",
        latitude=0.0,
        longitude=0.0,
        temperature_c=25.5,
        humidity_percent=60.0,
        apparent_temperature_c=27.0,
        precipitation_probability=20.0,
        precipitation_mm=0.0,
        weather_code=1,
        pressure_hpa=1013.25,
        cloud_cover_percent=30.0,
        wind_speed_kmh=15.0,
        wind_direction_deg=180.0,
        uv_index=5.0,
        weather_description="Mainly clear",
        comfort_level="Comfortable",
        wind_direction_cardinal="S",
        precipitation_risk="Low",
        uv_risk_level="Moderate",
        is_daytime=True,
    )
    
    writer = InfluxDBWeatherWriter()
    if writer.connect():
        success = writer.write_single_reading(test_reading)
        print(f"Test write successful: {success}")
        
        latest = writer.query_latest_readings()
        print(f"Latest readings: {latest}")
        
        writer.close()
    else:
        print("Could not connect to InfluxDB. Check your credentials in config.py")

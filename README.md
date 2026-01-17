# Weather Data Pipeline with Grafana Dashboard

A data engineering project that collects weather data from multiple cities worldwide, stores it in InfluxDB (time-series database), and visualizes it through Grafana dashboards.

## Live Dashboard

[View Live Dashboard](https://nurullomahmud.grafana.net/public-dashboards/30506b67a3474a5d9b47f027750a038f)

## Architecture
```
Open-Meteo API → Python Script → InfluxDB Cloud → Grafana Cloud
                     ↑
            GitHub Actions (every 30 min)
```

## Features

- Collects weather data for 6 cities: Tashkent, London, New York, Tokyo, Dubai, Singapore
- Fetches 11 weather parameters including temperature, humidity, wind, pressure, UV index
- Enriches data with calculated fields (comfort level, UV risk, wind direction)
- Automated data collection every 30 minutes via GitHub Actions
- Time-series storage in InfluxDB Cloud
- Interactive Grafana dashboard with 8 visualization panels

## Data Enrichment

| Field | Description |
|-------|-------------|
| comfort_level | Freezing, Cold, Cool, Comfortable, Warm, Hot, Extreme Heat |
| feels_like_c | Apparent temperature based on humidity and wind |
| wind_direction_cardinal | N, NE, E, SE, S, SW, W, NW |
| precipitation_risk | None, Low, Medium, High, Very High |
| uv_risk_level | Low, Moderate, High, Very High, Extreme |

## Dashboard Panels

1. Current Temperature by City
2. Temperature Trends (7 days)
3. Current Humidity
4. Wind Speed Comparison
5. Comfort Level Distribution
6. Atmospheric Pressure Trends

## Tech Stack

- **Data Source**: Open-Meteo API (free, no API key required)
- **Pipeline**: Python 3.11
- **Scheduler**: GitHub Actions
- **Database**: InfluxDB Cloud (time-series)
- **Visualization**: Grafana Cloud

## Project Structure
```
weather-grafana-project/
├── .github/workflows/
│   └── weather_pipeline.yml    # Scheduled job (every 30 min)
├── src/
│   ├── weather_client.py       # Fetches and enriches weather data
│   └── influx_client.py        # Writes data to InfluxDB
├── config.py                   # Configuration and city list
├── main.py                     # Entry point
├── requirements.txt
└── README.md
```

## Setup

### Prerequisites

- Python 3.9+
- InfluxDB Cloud account (free tier)
- Grafana Cloud account (free tier)

### Local Development

1. Clone the repository
```bash
   git clone https://github.com/NurulloMahmud/weather-grafana-project.git
   cd weather-grafana-project
```

2. Create virtual environment
```bash
   python -m venv venv
   source venv/bin/activate
```

3. Install dependencies
```bash
   pip install -r requirements.txt
```

4. Configure environment variables
```bash
   cp .env.example .env
   # Edit .env with your InfluxDB credentials
```

5. Run the pipeline
```bash
   python main.py
```

### GitHub Actions Deployment

Add these secrets to your repository (Settings → Secrets → Actions):

- `INFLUXDB_URL`
- `INFLUXDB_TOKEN`
- `INFLUXDB_ORG`
- `INFLUXDB_BUCKET`

The pipeline will run automatically every 30 minutes.

# CLI TARP Dashboard

Meteorological TARP (Triggered Action Response Plan) monitoring tool for mine site weather safety. Displays real-time wind, cold weather, and heat stress conditions with traffic-light status indicators in the terminal.

Built for a mine site (NEBC) where weather conditions — high winds, extreme cold, wind chill — directly trigger operational decisions under the site's TARP protocol.

## Features

- **Real-time TARP assessment** — Wind speed, wind chill, and humidex evaluated against site-specific thresholds
- **Traffic-light status** — Green/Yellow/Orange/Red indicators for immediate recognition
- **24-hour trend view** — Text-based historical data in the terminal
- **Continuous or one-shot mode** — Monitor in real-time with auto-refresh, or check once and exit
- **Minimal dependencies** — Runs on Python 3.8+ with only `requests` and `colorama`

## Screenshots

> *Screen renders to be added.*

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set your FTS API credentials
export FTS_API_SECRET="your_jwt_token_here"

# Continuous monitoring
python cli_dashboard.py

# One-time status check
python cli_dashboard.py --once
```

## Example Output

```
Mine Site - Meteorological TARP Dashboard (CLI)
====================================================

============================================================
OVERALL TARP STATUS: 🟢 GREEN - Normal
============================================================

┌─────────────────────────────────────────────────┐
│               Wind TARP Status                  │
│              🟢 GREEN - Normal                  │
└─────────────────────────────────────────────────┘

Current Weather:
  Temperature    : 5.2 °C
  Wind Speed     : 12.5 km/h
  Wind Gust      : 15.8 km/h
```

## Project Structure

```
├── cli_dashboard.py       # Main entry point
├── cli_display.py         # Terminal UI rendering
├── config.py              # Configuration + TARP thresholds
├── data/
│   └── data_manager.py    # FTS API client
├── logic/
│   ├── tarp_analyzer.py   # TARP status evaluation
│   ├── humidex.py         # Heat stress calculations
│   └── wind_chill.py      # Wind chill calculations
├── test_cli_dashboard.py  # Unit tests
└── requirements.txt
```

## TARP Thresholds

| Condition | 🟢 Green | 🟡 Yellow | 🟠 Orange | 🔴 Red |
|-----------|----------|-----------|-----------|--------|
| Wind | 0–50 km/h | 50–70 km/h | 70–100 km/h | >100 km/h |
| Cold (wind chill) | > -25°C | -25 to -35°C | -35 to -45°C | < -45°C |
| Heat (humidex) | < 30 | 30–33.9 | 34–37.9 | ≥ 38 |

## Data Source

Fetches real-time weather data from the FTS 360 API. Set credentials via environment variables (`FTS_API_SECRET`, `FTS_STATION_ID`).

## Testing

```bash
python test_cli_dashboard.py
```

Tests cover TARP logic, wind chill, and humidex calculations without requiring API access.

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `FTS_API_SECRET` | Yes | FTS 360 API authentication token |
| `FTS_STATION_ID` | No | Station ID (defaults to Upper Station) |

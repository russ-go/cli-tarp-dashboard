1|"""
2|Configuration settings for CLI Meteo Target Dashboard.
3|
4|This module contains all configuration constants, API keys, coordinates,
5|and other settings used throughout the CLI application.
6|"""
7|
8|import os
9|from typing import Dict, List
10|
11|# =============================================================================
12|# API Configuration
13|# =============================================================================
14|
15|# FTS API Configuration
16|FTS_API_URL = "https://fts360api.com/data/v1/agencies/224/records/csv"
17|FTS_API_SECRET = os.getenv("FTS_API_SECRET")
18|FTS_STATION_ID = os.getenv("FTS_STATION_ID")
19|
20|# Validate at import time
21|if not FTS_API_SECRET:
22|    raise RuntimeError("FTS_API_SECRET environment variable is not set")
23|if not FTS_STATION_ID:
24|    raise RuntimeError("FTS_STATION_ID environment variable is not set")
25|
26|
27|# Meteoblue API Configuration (not used in this dashboard, but included for completeness)
28|METEOBLUE_API_URL = "https://my.meteoblue.com/packages/basic-day"
29|METEOBLUE_API_KEY = os.getenv("METEOBLUE_API_KEY", "")
30|
31|# =============================================================================
32|# Location Configuration
33|# =============================================================================
34|
35|# Mine Site Location (using lower station for current conditions)
36|MINE_SITE_LOCATION: List[float] = [54.82, -121.08, 900]  # Lower station
37|
38|# Timezone Configuration
39|LOCAL_TIMEZONE = "UTC"  # Use UTC timezone
40|
41|# =============================================================================
42|# Data Processing Configuration
43|# =============================================================================
44|
45|# FTS Data Column Mapping
46|FTS_COLUMN_MAPPING: Dict[str, str] = {
47|    "WSpeak": "Wind Gust (km/h)",
48|    "SnowDep": "Snow Depth (m)",
49|    "WDpeak": "Wind Direction - Peak",
50|    "Rn_1": "Rain (mm)",
51|    "TA": "Temperature (C)",
52|    "RnTotal": "Rain, YTD (mm)",
53|    "WDavg10": "Wind Direction",
54|    "RH": "Relative Humidity (%)",
55|    "WSavg10": "Wind Speed (kmh)",
56|}
57|
58|# Columns to drop from FTS data (not needed for TARP analysis)
59|FTS_COLUMNS_TO_DROP = [
60|    "Snow Depth (m)",
61|    "Wind Direction - Peak",
62|    "Wind Direction",
63|    "Rain (mm)",
64|    "Rain, YTD (mm)",
65|]
66|
67|# =============================================================================
68|# TARP Thresholds
69|# =============================================================================
70|
71|# Wind TARP thresholds (km/h)
72|WIND_TARP_THRESHOLDS = {
73|    "GREEN": {"min": 0, "max": 50, "level": "Normal", "color": "green"},
74|    "YELLOW": {"min": 50, "max": 70, "level": "Caution", "color": "yellow"},
75|    "ORANGE": {"min": 70, "max": 100, "level": "Warning", "color": "orange"},
76|    "RED": {"min": 100, "max": float('inf'), "level": "Danger", "color": "red"},
77|}
78|
79|# Cold Weather TARP thresholds (Wind Chill in °C)
80|COLD_TARP_THRESHOLDS = {
81|    "GREEN": {"max": -25, "level": "Normal", "color": "green"},
82|    "YELLOW": {"min": -25, "max": -35, "level": "Caution", "color": "yellow"},
83|    "ORANGE": {"min": -35, "max": -45, "level": "Warning", "color": "orange"},
84|    "RED": {"min": -45, "max": float('-inf'), "level": "Danger", "color": "red"},
85|}
86|
87|# Heat Stress TARP thresholds (Humidex)
88|HEAT_TARP_THRESHOLDS = {
89|    "GREEN": {"max": 29.9, "level": "Normal", "color": "green"},
90|    "YELLOW": {"min": 30.0, "max": 33.9, "level": "Caution", "color": "yellow"},
91|    "ORANGE": {"min": 34.0, "max": 37.9, "level": "Warning", "color": "orange"},
92|    "RED": {"min": 38.0, "max": float('inf'), "level": "Danger", "color": "red"},
93|}
94|
95|# =============================================================================
96|# CLI Configuration
97|# =============================================================================
98|
99|# Refresh interval (seconds)
100|REFRESH_INTERVAL = 300  # 5 minutes
101|
102|# Application title
103|APP_TITLE = "Mine Site - Meteorological TARP Dashboard (CLI)"
104|
105|# Status symbols for CLI display
106|STATUS_SYMBOLS = {
107|    "GREEN": "🟢",
108|    "YELLOW": "🟡",
109|    "ORANGE": "🟠",
110|    "RED": "🔴"
111|}
112|
113|# Color codes for CLI (fallback if colorama not available)
114|COLOR_CODES = {
115|    "green": "\033[92m",
116|    "yellow": "\033[93m",
117|    "orange": "\033[38;5;208m",  # Orange color
118|    "red": "\033[91m",
119|    "reset": "\033[0m",
120|    "bold": "\033[1m",
121|    "underline": "\033[4m"
122|}
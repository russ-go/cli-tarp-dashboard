"""
TARP (Triggered Action Response Plan) analyzer.

This module provides functions for analyzing meteorological conditions
and determining TARP status levels for wind and cold weather conditions.
"""

from typing import Dict, Optional, List

from config import WIND_TARP_THRESHOLDS, COLD_TARP_THRESHOLDS, HEAT_TARP_THRESHOLDS
from logic.wind_chill import calculate_wind_chill
from logic.humidex import calculate_humidex


def get_wind_status(wind_speed: float) -> Dict:
    """
    Determine wind TARP status based on wind speed.

    Args:
        wind_speed: Wind speed in km/h

    Returns:
        Dictionary with status information:
        {
            "status": "GREEN" | "YELLOW" | "ORANGE" | "RED",
            "level": "Normal" | "Caution" | "Warning" | "Danger",
            "color": "green" | "yellow" | "orange" | "red"
        }
    """
    if wind_speed <= WIND_TARP_THRESHOLDS["GREEN"]["max"]:
        status = WIND_TARP_THRESHOLDS["GREEN"].copy()
        status["status"] = "GREEN"
        return status
    elif wind_speed <= WIND_TARP_THRESHOLDS["YELLOW"]["max"]:
        status = WIND_TARP_THRESHOLDS["YELLOW"].copy()
        status["status"] = "YELLOW"
        return status
    elif wind_speed <= WIND_TARP_THRESHOLDS["ORANGE"]["max"]:
        status = WIND_TARP_THRESHOLDS["ORANGE"].copy()
        status["status"] = "ORANGE"
        return status
    else:
        status = WIND_TARP_THRESHOLDS["RED"].copy()
        status["status"] = "RED"
        return status


def get_cold_status(temperature: float, wind_speed: Optional[float] = None) -> Dict:
    """
    Determine cold weather TARP status based on temperature and wind chill.

    Uses wind chill if wind conditions warrant it, otherwise uses air temperature.

    Args:
        temperature: Air temperature in °C
        wind_speed: Wind speed in km/h (optional, for wind chill calculation)

    Returns:
        Dictionary with status information:
        {
            "status": "GREEN" | "YELLOW" | "ORANGE" | "RED",
            "level": "Normal" | "Caution" | "Warning" | "Danger",
            "color": "green" | "yellow" | "orange" | "red",
            "effective_temp": effective temperature used for determination,
            "used_wind_chill": boolean indicating if wind chill was used
        }
    """
    # Calculate effective temperature (wind chill if applicable)
    effective_temp = temperature
    used_wind_chill = False

    if wind_speed is not None:
        wind_chill = calculate_wind_chill(temperature, wind_speed)
        if wind_chill is not None:
            effective_temp = wind_chill
            used_wind_chill = True

    # Determine status based on effective temperature
    if effective_temp > COLD_TARP_THRESHOLDS["GREEN"]["max"]:
        status = COLD_TARP_THRESHOLDS["GREEN"].copy()
        status["status"] = "GREEN"
    elif effective_temp > COLD_TARP_THRESHOLDS["YELLOW"]["max"]:
        status = COLD_TARP_THRESHOLDS["YELLOW"].copy()
        status["status"] = "YELLOW"
    elif effective_temp > COLD_TARP_THRESHOLDS["ORANGE"]["max"]:
        status = COLD_TARP_THRESHOLDS["ORANGE"].copy()
        status["status"] = "ORANGE"
    else:
        status = COLD_TARP_THRESHOLDS["RED"].copy()
        status["status"] = "RED"

    # Add additional info
    status["effective_temp"] = round(effective_temp, 1)
    status["used_wind_chill"] = used_wind_chill

    return status


def get_heat_status(temperature: float, relative_humidity: Optional[float] = None) -> Optional[Dict]:
    """
    Determine heat stress TARP status based on temperature and humidex.

    Args:
        temperature: Air temperature in °C
        relative_humidity: Relative humidity in %

    Returns:
        Dictionary with status information or None if not applicable (e.g. temp <= 0):
        {
            "status": "GREEN" | "YELLOW" | "ORANGE" | "RED",
            "level": "Normal" | "Caution" | "Warning" | "Danger",
            "color": "green" | "yellow" | "orange" | "red",
            "effective_temp": effective temperature used for determination,
            "used_humidex": boolean indicating if humidex was calculated and applied
        }
    """
    if temperature <= 0:
        return None

    effective_temp = temperature
    used_humidex = False

    if relative_humidity is not None:
        humidex = calculate_humidex(temperature, relative_humidity)
        if humidex is not None and humidex > temperature:
            effective_temp = humidex
            used_humidex = True

    if effective_temp >= HEAT_TARP_THRESHOLDS["RED"]["min"]:
        status = HEAT_TARP_THRESHOLDS["RED"].copy()
        status["status"] = "RED"
    elif effective_temp >= HEAT_TARP_THRESHOLDS["ORANGE"]["min"]:
        status = HEAT_TARP_THRESHOLDS["ORANGE"].copy()
        status["status"] = "ORANGE"
    elif effective_temp >= HEAT_TARP_THRESHOLDS["YELLOW"]["min"]:
        status = HEAT_TARP_THRESHOLDS["YELLOW"].copy()
        status["status"] = "YELLOW"
    else:
        status = HEAT_TARP_THRESHOLDS["GREEN"].copy()
        status["status"] = "GREEN"

    status["effective_temp"] = round(effective_temp, 1)
    status["used_humidex"] = used_humidex

    return status


def analyze_tarp_conditions(weather_data: Dict, historical_data: Optional[List[Dict]] = None) -> Dict:
    """
    Analyze complete TARP conditions from weather data.

    Args:
        weather_data: Dictionary with weather data from DataManager
        historical_data: Optional list of historical weather data points for charts

    Returns:
        Dictionary with complete TARP analysis:
        {
            "wind": wind status dict,
            "cold": cold status dict,
            "overall_status": "GREEN" | "YELLOW" | "ORANGE" | "RED",
            "overall_level": "Normal" | "Caution" | "Warning" | "Danger",
            "overall_color": "green" | "yellow" | "orange" | "red",
            "timestamp": weather data timestamp,
            "raw_data": original weather data,
            "historical_data": historical data for charts
        }
    """
    wind_speed = weather_data.get("wind_speed", 0)
    temperature = weather_data.get("temperature", 0)
    relative_humidity = weather_data.get("relative_humidity", None)
    wind_gust = weather_data.get("wind_gust", wind_speed)  # Use gust if available, otherwise speed

    # Get individual statuses
    wind_status = get_wind_status(wind_gust)  # Use wind gust for wind TARP
    cold_status = get_cold_status(temperature, wind_speed)
    heat_status = get_heat_status(temperature, relative_humidity)

    # Determine overall status (most severe)
    status_priority = {"GREEN": 0, "YELLOW": 1, "ORANGE": 2, "RED": 3}
    wind_priority = status_priority[wind_status["status"]]
    cold_priority = status_priority[cold_status["status"]]
    heat_priority = status_priority[heat_status["status"]] if heat_status else -1

    overall_priority = max(wind_priority, cold_priority, heat_priority)
    
    if overall_priority == heat_priority:
        overall_status = heat_status["status"]
        overall_level = heat_status["level"]
        overall_color = heat_status["color"]
    elif overall_priority == wind_priority:
        overall_status = wind_status["status"]
        overall_level = wind_status["level"]
        overall_color = wind_status["color"]
    else:
        overall_status = cold_status["status"]
        overall_level = cold_status["level"]
        overall_color = cold_status["color"]

    result = {
        "wind": wind_status,
        "cold": cold_status,
        "overall_status": overall_status,
        "overall_level": overall_level,
        "overall_color": overall_color,
        "timestamp": weather_data.get("timestamp"),
        "raw_data": weather_data,
        "historical_data": historical_data
    }
    
    if heat_status:
        result["heat"] = heat_status
        
    return result
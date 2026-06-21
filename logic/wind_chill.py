"""
Wind chill calculation utilities.

This module provides functions for calculating wind chill temperature
based on air temperature and wind speed.
"""

import math
from typing import Optional


def calculate_wind_chill(temperature: float, wind_speed: float) -> Optional[float]:
    """
    Calculate wind chill temperature using the Canadian Wind Chill Index.

    Formula: T_wc = 13.12 + 0.6215*T - 11.37*(V^0.16) + 0.3965*T*(V^0.16)
    where:
    - T_wc is the wind chill index in °C
    - T is the air temperature in °C
    - V is the wind speed in km/h

    Wind chill is only calculated when:
    - Wind speed > 4.8 km/h (3 mph)
    - Air temperature ≤ 10°C

    Args:
        temperature: Air temperature in °C
        wind_speed: Wind speed in km/h

    Returns:
        Wind chill temperature in °C, or None if conditions not met
    """
    # Wind chill only applies when wind speed > 4.8 km/h and temperature ≤ 10°C
    if wind_speed <= 4.8 or temperature > 10.0:
        return None

    try:
        # Calculate wind chill using the formula
        v_power = math.pow(wind_speed, 0.16)
        wind_chill = (13.12 + 0.6215 * temperature -
                     11.37 * v_power +
                     0.3965 * temperature * v_power)

        # Round to 1 decimal place for consistency
        return round(wind_chill, 1)

    except (ValueError, OverflowError) as e:
        # Handle invalid calculations (e.g., negative wind speeds)
        print(f"Error calculating wind chill: {e}")
        return None
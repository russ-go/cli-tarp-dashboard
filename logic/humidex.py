"""
Humidex calculation utilities.

This module provides functions for calculating the Humidex
based on air temperature and relative humidity.
"""

import math
from typing import Optional


def calculate_humidex(temperature: float, relative_humidity: float) -> Optional[float]:
    """
    Calculate the Humidex using the Environment Canada formula.

    Humidex = T + (5/9) * (e - 10.0)
    where e is the vapour pressure:
    e = 6.11 * exp(5417.7530 * (1/273.16 - 1/(273.15 + T_dew)))

    Args:
        temperature: Air temperature in °C
        relative_humidity: Relative humidity in %

    Returns:
        Humidex value in °C, or actual temperature if Humidex is lower,
        or None if conditions are invalid (e.g. temperature <= 0°C).
    """
    if temperature <= 0.0 or relative_humidity is None or relative_humidity <= 0 or relative_humidity > 100:
        return None

    try:
        # Calculate dew point using Magnus formula
        # T_dew = (243.04 * (ln(RH/100) + (17.625 * T)/(243.04 + T))) / (17.625 - (ln(RH/100) + (17.625 * T)/(243.04 + T)))
        
        alpha = (17.625 * temperature) / (243.04 + temperature)
        rh_term = math.log(relative_humidity / 100.0)
        numerator = 243.04 * (rh_term + alpha)
        denominator = 17.625 - (rh_term + alpha)
        t_dew = numerator / denominator

        # Calculate vapour pressure 'e' in mb
        e = 6.11 * math.exp(5417.7530 * (1.0 / 273.16 - 1.0 / (273.15 + t_dew)))

        # Calculate Humidex
        humidex = temperature + (5.0 / 9.0) * (e - 10.0)

        # Humidex only matters if it's higher than the actual temperature
        if humidex < temperature:
            return temperature

        return round(humidex, 1)

    except (ValueError, OverflowError, ZeroDivisionError) as e:
        print(f"Error calculating humidex: {e}")
        return None

"""
CLI display utilities for the Meteo Target Dashboard.

This module provides functions for displaying TARP status and weather data
in a console interface with colored output.
"""

import os
import sys
from datetime import datetime
from typing import Dict, Optional, List

try:
    from colorama import init, Fore, Back, Style
    COLORAMA_AVAILABLE = True
    init(autoreset=True)
except ImportError:
    COLORAMA_AVAILABLE = False

from config import (
    APP_TITLE,
    STATUS_SYMBOLS,
    COLOR_CODES,
    WIND_TARP_THRESHOLDS,
    COLD_TARP_THRESHOLDS,
    HEAT_TARP_THRESHOLDS
)


class CLIDisplay:
    """Handles console display for the CLI dashboard."""

    def __init__(self, use_color: bool = True):
        """Initialize the CLI display."""
        self.use_color = use_color and COLORAMA_AVAILABLE

    def clear_screen(self):
        """Clear the console screen."""
        print('\033[H\033[J', end='')

    def print_header(self):
        """Print the application header."""
        self._print_colored(f"\n{APP_TITLE}\n", "bold")
        self._print_colored("=" * len(APP_TITLE), "underline")
        print()

    def print_timestamp(self, timestamp: Optional[datetime] = None):
        """Print the current timestamp."""
        if timestamp is None:
            timestamp = datetime.now()

        time_str = timestamp.strftime("%Y-%m-%d %H:%M:%S %Z")
        self._print_colored(f"Data Timestamp: {time_str}\n", "bold")

    def print_status_cards_row(self, cards: List[tuple], width: int = 38):
        """Print multiple status cards side-by-side."""
        if not cards:
            return

        # Prepare each card's lines
        all_card_lines = []
        for title, status_dict in cards:
            status = status_dict["status"]
            level = status_dict["level"]
            color = status_dict["color"]
            symbol = STATUS_SYMBOLS.get(status, "⚪")

            lines = []
            lines.append(f"┌{'─' * (width - 2)}┐")
            lines.append(f"│{title.center(width - 2)}│")
            lines.append(f"├{'─' * (width - 2)}┤")

            # Status line with color
            status_line = f"{symbol} {status} - {level}"
            colored_status = self._colorize(status_line, color, bold=True)
            
            visual_offset = 1 if any(symbol == s for s in STATUS_SYMBOLS.values()) or symbol == "⚪" else 0
            target_len = width - 2 + len(colored_status) - len(status_line) - visual_offset
            lines.append(f"│{colored_status.center(target_len)}│")

            lines.append(f"└{'─' * (width - 2)}┘")
            all_card_lines.append(lines)

        # Print the cards side-by-side
        num_lines = len(all_card_lines[0])
        for i in range(num_lines):
            row_parts = []
            for card_lines in all_card_lines:
                row_parts.append(card_lines[i])
            print("  ".join(row_parts))
        print()

    def print_details_columns(self, weather_data: Dict, historical_data: List[Dict], cold_status: Dict, heat_status: Optional[Dict] = None):
        """Print weather data and historical trend in one column, and cold/heat details in another column."""
        left_col_lines = []
        right_col_lines = []

        # Left Column - Current Weather Conditions
        left_col_lines.append("Current Weather Conditions:")
        left_col_lines.append("-" * 30)
        data_items = [
            ("Temperature", f"{weather_data.get('temperature', 'N/A')} °C"),
            ("Relative Hum.", f"{weather_data.get('relative_humidity', 'N/A')} %"),
            ("Wind Speed", f"{weather_data.get('wind_speed', 'N/A')} km/h"),
            ("Wind Gust", f"{weather_data.get('wind_gust', 'N/A')} km/h"),
        ]
        for label, value in data_items:
            left_col_lines.append(f"{label:<15}: {value}")
        left_col_lines.append("")

        # Left Column - 24-Hour Weather Trends
        left_col_lines.append(f"24-Hour Weather Trends (Last {len(historical_data) if historical_data else 0} records):")
        left_col_lines.append("-" * 60)
        if historical_data:
            temps = [r.get('temperature', 0) for r in historical_data if r.get('temperature') is not None]
            winds = [r.get('wind_speed', 0) for r in historical_data if r.get('wind_speed') is not None]
            if temps:
                avg_temp = sum(temps) / len(temps)
                min_temp = min(temps)
                max_temp = max(temps)
                left_col_lines.append(f"Temperature: Avg {avg_temp:.1f}°C (Min: {min_temp:.1f}°C, Max: {max_temp:.1f}°C)")
            if winds:
                avg_wind = sum(winds) / len(winds)
                min_wind = min(winds)
                max_wind = max(winds)
                left_col_lines.append(f"Wind Speed:  Avg {avg_wind:.1f} km/h (Min: {min_wind:.1f} km/h, Max: {max_wind:.1f} km/h)")
        else:
            left_col_lines.append("No historical data available for trends.")
        left_col_lines.append("")

        # Right Column - Cold Weather or Heat Stress Details
        temp = weather_data.get('temperature')
        
        if temp is not None and temp >= 0:
            if heat_status:
                right_col_lines.append("Heat Stress Details:")
                right_col_lines.append("-" * 25)
                right_col_lines.append(f"Effective Temp: {heat_status.get('effective_temp', 'N/A')}")
                if heat_status.get("used_humidex", False):
                    right_col_lines.append("(Humidex applied)")
                else:
                    right_col_lines.append("(Air temperature used)")
        else:
            right_col_lines.append("Cold Weather Details:")
            right_col_lines.append("-" * 25)
            right_col_lines.append(f"Effective Temp: {cold_status.get('effective_temp', 'N/A')} °C")
            if cold_status.get("used_wind_chill", False):
                right_col_lines.append("(Wind chill applied)")
            else:
                right_col_lines.append("(Air temperature used)")
        right_col_lines.append("")

        # Pad the columns so they have the same number of lines
        max_lines = max(len(left_col_lines), len(right_col_lines))
        left_col_lines.extend([""] * (max_lines - len(left_col_lines)))
        right_col_lines.extend([""] * (max_lines - len(right_col_lines)))

        # Print columns side by side
        for left, right in zip(left_col_lines, right_col_lines):
            print(f"{left:<65} | {right}")
        print()

    def print_status_card(self, title: str, status_dict: Dict, width: int = 50):
        """Print a status card for wind or cold conditions."""
        status = status_dict["status"]
        level = status_dict["level"]
        color = status_dict["color"]
        symbol = STATUS_SYMBOLS.get(status, "⚪")

        # Create the card
        lines = []
        lines.append(f"┌{'─' * (width - 2)}┐")
        lines.append(f"│{title.center(width - 2)}│")
        lines.append(f"├{'─' * (width - 2)}┤")

        # Status line with color
        status_line = f"{symbol} {status} - {level}"
        colored_status = self._colorize(status_line, color, bold=True)
        
        # Emojis take 2 terminal columns but len() is 1. We subtract 1 to align the right border.
        visual_offset = 1 if any(symbol == s for s in STATUS_SYMBOLS.values()) or symbol == "⚪" else 0
        target_len = width - 2 + len(colored_status) - len(status_line) - visual_offset
        lines.append(f"│{colored_status.center(target_len)}│")

        lines.append(f"└{'─' * (width - 2)}┘")

        # Print the card
        for line in lines:
            print(line)

    def print_overall_status(self, tarp_analysis: Dict):
        """Print the overall TARP status."""
        overall_status = tarp_analysis["overall_status"]
        overall_level = tarp_analysis["overall_level"]
        overall_color = tarp_analysis["overall_color"]
        symbol = STATUS_SYMBOLS.get(overall_status, "⚪")

        print("\n" + "=" * 60)
        self._print_colored(f"OVERALL TARP STATUS: {symbol} {overall_status} - {overall_level}", overall_color, bold=True)
        print("=" * 60 + "\n")

    def print_weather_data(self, weather_data: Dict):
        """Print raw weather data."""
        print("Current Weather Conditions:")
        print("-" * 30)

        data_items = [
            ("Temperature", f"{weather_data.get('temperature', 'N/A')} °C"),
            ("Relative Hum.", f"{weather_data.get('relative_humidity', 'N/A')} %"),
            ("Wind Speed", f"{weather_data.get('wind_speed', 'N/A')} km/h"),
            ("Wind Gust", f"{weather_data.get('wind_gust', 'N/A')} km/h"),
        ]

        for label, value in data_items:
            print(f"{label:<15}: {value}")

        print()

    def print_cold_status_details(self, cold_status: Dict):
        """Print detailed cold weather status information."""
        effective_temp = cold_status.get("effective_temp", "N/A")
        used_wind_chill = cold_status.get("used_wind_chill", False)

        print("Cold Weather Details:")
        print("-" * 25)
        print(f"Effective Temp: {effective_temp} °C")

        if used_wind_chill:
            print("(Wind chill applied)")
        else:
            print("(Air temperature used)")

        print()

    def print_heat_status_details(self, heat_status: Dict):
        """Print detailed heat stress status information."""
        effective_temp = heat_status.get("effective_temp", "N/A")
        used_humidex = heat_status.get("used_humidex", False)

        print("Heat Stress Details:")
        print("-" * 25)
        print(f"Effective Temp: {effective_temp}")

        if used_humidex:
            print("(Humidex applied)")
        else:
            print("(Air temperature used)")

        print()

    def print_thresholds(self):
        """Print TARP thresholds for reference."""
        print("TARP Thresholds Reference:")
        print("=" * 40)

        print("Wind TARP (km/h):")
        for status, info in WIND_TARP_THRESHOLDS.items():
            symbol = STATUS_SYMBOLS.get(status, "⚪")
            self._print_colored(f"  {symbol} {status}: {info['min']} - {info['max']} km/h ({info['level']})", info["color"])

        print("\nCold Weather TARP (°C):")
        for status, info in COLD_TARP_THRESHOLDS.items():
            symbol = STATUS_SYMBOLS.get(status, "⚪")
            if status == "GREEN":
                range_str = f"> {info['max']} °C"
            else:
                range_str = f"{info['min']} - {info['max']} °C"
            self._print_colored(f"  {symbol} {status}: {range_str} ({info['level']})", info["color"])

        print("\nHeat Stress TARP (Humidex):")
        for status, info in HEAT_TARP_THRESHOLDS.items():
            symbol = STATUS_SYMBOLS.get(status, "⚪")
            if status == "GREEN":
                range_str = f"< {info['max']}"
            elif status == "RED":
                range_str = f">= {info['min']}"
            else:
                range_str = f"{info['min']} - {info['max']}"
            self._print_colored(f"  {symbol} {status}: {range_str} ({info['level']})", info["color"])

        print()

    def print_historical_trend(self, historical_data: List[Dict], hours: int = 24):
        """Print a simple text-based trend chart."""
        if not historical_data:
            print("No historical data available for trends.")
            return

        print(f"\n24-Hour Weather Trends (Last {len(historical_data)} records):")
        print("-" * 60)

        # Show summary statistics
        temps = [r.get('temperature', 0) for r in historical_data if r.get('temperature') is not None]
        winds = [r.get('wind_speed', 0) for r in historical_data if r.get('wind_speed') is not None]

        if temps:
            avg_temp = sum(temps) / len(temps)
            min_temp = min(temps)
            max_temp = max(temps)
            print(f"Temperature: Avg {avg_temp:.1f}°C (Min: {min_temp:.1f}°C, Max: {max_temp:.1f}°C)")
        if winds:
            avg_wind = sum(winds) / len(winds)
            min_wind = min(winds)
            max_wind = max(winds)
            print(f"Wind Speed:  Avg {avg_wind:.1f} km/h (Min: {min_wind:.1f} km/h, Max: {max_wind:.1f} km/h)")
        print()

    def print_error(self, message: str):
        """Print an error message."""
        self._print_colored(f"ERROR: {message}", "red", bold=True)

    def print_success(self, message: str):
        """Print a success message."""
        self._print_colored(f"SUCCESS: {message}", "green")

    def print_info(self, message: str):
        """Print an info message."""
        print(f"INFO: {message}")

    def _print_colored(self, text: str, color: str, bold: bool = False):
        """Print text with color."""
        if self.use_color:
            colored_text = self._colorize(text, color, bold)
            print(colored_text)
        else:
            print(text)

    def _colorize(self, text: str, color: str, bold: bool = False) -> str:
        """Apply color to text."""
        if not self.use_color:
            return text

        if COLORAMA_AVAILABLE:
            color_map = {
                "green": Fore.GREEN,
                "yellow": Fore.YELLOW,
                "orange": Fore.RED,  # Colorama doesn't have orange, use red
                "red": Fore.RED,
                "bold": Style.BRIGHT,
                "reset": Style.RESET_ALL
            }

            colored = ""
            if bold:
                colored += Style.BRIGHT
            colored += color_map.get(color, "")
            colored += text
            colored += Style.RESET_ALL
            return colored
        else:
            # Fallback to ANSI codes
            code = COLOR_CODES.get(color, "")
            bold_code = COLOR_CODES.get("bold", "") if bold else ""
            reset = COLOR_CODES.get("reset", "")
            return f"{bold_code}{code}{text}{reset}"
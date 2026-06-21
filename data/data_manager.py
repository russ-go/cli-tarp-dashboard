"""
Data manager for fetching current weather data from FTS API.

This module provides a clean interface for retrieving current meteorological
data required for TARP status determination.
"""

import logging
from datetime import datetime, timedelta
from io import StringIO
from typing import Dict, Optional, List
import csv
import requests
from zoneinfo import ZoneInfo

from config import (
    FTS_API_URL,
    FTS_API_SECRET,
    FTS_STATION_ID,
    FTS_COLUMN_MAPPING,
    FTS_COLUMNS_TO_DROP,
    LOCAL_TIMEZONE,
)

# Configure logging
logger = logging.getLogger(__name__)


class DataManager:
    """Manages data fetching and processing from FTS API."""

    def __init__(self):
        """Initialize the data manager."""
        self.api_url = FTS_API_URL
        self.api_secret = FTS_API_SECRET
        self.station_id = FTS_STATION_ID

    def fetch_current_weather(self) -> Optional[Dict]:
        """
        Fetch current weather data from FTS API.

        Returns:
            Dictionary with current weather data:
            {
                "wind_speed": float,  # km/h
                "wind_gust": float,   # km/h
                "temperature": float, # °C
                "timestamp": str,     # ISO format
            }
            Returns None if data fetch fails.
        """
        try:
            # Get data for the last 24 hours to ensure we have recent data
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(hours=24)

            api_start_date = start_date.strftime("%Y-%m-%dT%H:%M:%SZ")
            api_end_date = end_date.strftime("%Y-%m-%dT%H:%M:%SZ")

            # Fetch data from API
            data_list = self._fetch_fts_data(api_start_date, api_end_date)

            if data_list is None or not data_list:
                logger.warning("No data available from FTS API")
                return None

            # Get the most recent record
            latest_data = self._get_latest_record(data_list)

            if latest_data is None:
                logger.warning("No valid latest record found")
                return None

            # Extract required fields
            weather_data = {
                "wind_speed": latest_data.get("Wind Speed (kmh)", None),
                "wind_gust": latest_data.get("Wind Gust (km/h)", None),
                "temperature": latest_data.get("Temperature (C)", None),
                "relative_humidity": latest_data.get("Relative Humidity (%)", None),
                "timestamp": latest_data.get("Date", None),
            }

            # Validate data
            if not self._validate_weather_data(weather_data):
                logger.warning("Weather data validation failed")
                return None

            logger.info(f"Successfully fetched current weather data: {weather_data}")
            return weather_data

        except Exception as e:
            logger.error(f"Error fetching current weather: {e}")
            return None

    def fetch_historical_weather(self) -> Optional[List[Dict]]:
        """
        Fetch historical weather data from FTS API for the last 24 hours.

        Returns:
            List of dictionaries with historical weather data:
            [
                {
                    "time": datetime,      # Local timezone datetime
                    "wind_speed": float,   # km/h
                    "temperature": float,  # °C
                    "relative_humidity": float, # %
                },
                ...
            ]
            Returns None if data fetch fails.
        """
        try:
            # Get data for the last 24 hours
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(hours=24)

            api_start_date = start_date.strftime("%Y-%m-%dT%H:%M:%SZ")
            api_end_date = end_date.strftime("%Y-%m-%dT%H:%M:%SZ")

            # Fetch data from API
            data_list = self._fetch_fts_data(api_start_date, api_end_date)

            if data_list is None or not data_list:
                logger.warning("No historical data available from FTS API")
                return None

            # Convert list of dicts to chart format
            historical_data = []
            for record in data_list:
                try:
                    # Extract required fields for each record
                    chart_record = {
                        "time": record.get("Date", None),  # Date is already processed
                        "wind_speed": record.get("Wind Speed (kmh)", None),
                        "wind_gust": record.get("Wind Gust (km/h)", None),
                        "temperature": record.get("Temperature (C)", None),
                        "relative_humidity": record.get("Relative Humidity (%)", None),
                    }

                    # Only include records with valid data
                    if (chart_record["wind_speed"] is not None and
                        chart_record["temperature"] is not None):
                        historical_data.append(chart_record)

                except Exception as e:
                    logger.warning(f"Error processing historical record: {e}")
                    continue

            # Sort by time (should already be sorted, but ensure)
            historical_data.sort(key=lambda x: x["time"])

            logger.info(f"Successfully fetched {len(historical_data)} historical records")
            return historical_data

        except Exception as e:
            logger.error(f"Error fetching historical weather: {e}")
            return None

    def _fetch_fts_data(self, start_date: str, end_date: str) -> Optional[List[Dict]]:
        """
        Fetch FTS data from the API for the given date range.

        Args:
            start_date: Start date in ISO format
            end_date: End date in ISO format

        Returns:
            Processed list of dictionaries with FTS weather data, or None if failed
        """
        try:
            # Prepare API request
            headers = {"Authorization": f"Bearer {self.api_secret}"}
            params = {
                "stationIds": self.station_id,
                "startDate": start_date,
                "endDate": end_date,
                "addRefId": "false"
            }

            logger.info(f"Fetching FTS data from {start_date} to {end_date}")

            # Make API request
            response = requests.get(self.api_url, headers=headers, params=params, timeout=30)
            response.raise_for_status()

            # Parse CSV data
            csv_data = response.content.decode("utf-8")
            if not csv_data.strip():
                logger.warning("Empty response from FTS API")
                return None

            # Parse CSV using csv.DictReader
            csv_reader = csv.DictReader(StringIO(csv_data))
            raw_data = list(csv_reader)

            if not raw_data:
                logger.warning("Empty data returned from FTS API")
                return None

            # Process the data
            processed_data = self._process_fts_data(raw_data)

            logger.info(f"Successfully fetched {len(processed_data)} records from FTS API")
            return processed_data

        except requests.RequestException as e:
            logger.error(f"FTS API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching FTS data: {e}")
            return None

    def _process_fts_data(self, raw_data: List[Dict]) -> List[Dict]:
        """
        Process raw FTS data into the required format.

        Args:
            raw_data: Raw list of dictionaries from FTS API

        Returns:
            Processed list of dictionaries with proper column names and types
        """
        try:
            processed_data = []
            
            for row in raw_data:
                # Parse Date
                # FTS date format is usually ISO-like, check actual format if needed.
                # Assuming ISO: datetime.fromisoformat(row["Date"])
                try:
                    dt = datetime.fromisoformat(row["Date"].replace("Z", "+00:00"))
                except (ValueError, KeyError):
                    logger.warning(f"Invalid date format: {row.get('Date', 'N/A')}")
                    continue
                
                # Convert Timezone
                try:
                    dt = dt.astimezone(ZoneInfo(LOCAL_TIMEZONE))
                except Exception:
                    # Fallback if timezone not available
                    dt = dt.replace(tzinfo=None)  # Remove timezone info
                
                # Create new record with mapped columns
                new_record = {"Date": dt}
                for old_col, new_col in FTS_COLUMN_MAPPING.items():
                    if old_col in row:
                        # Convert to float/int
                        try:
                            val = float(row[old_col])
                        except (ValueError, TypeError):
                            val = None
                        new_record[new_col] = val
                
                processed_data.append(new_record)
            
            # Sort by Date
            processed_data.sort(key=lambda x: x["Date"])

            logger.info("FTS data processing completed successfully")
            return processed_data

        except Exception as e:
            logger.error(f"Error processing FTS data: {e}")
            raise

    def _get_latest_record(self, data_list: List[Dict]) -> Optional[Dict]:
        """
        Get the most recent record from FTS data.

        Args:
            data_list: Processed list of dictionaries from FTS API

        Returns:
            Dictionary containing the latest record, or None if empty
        """
        if not data_list:
            return None

        # Since data is already sorted by date, the last record is the most recent
        latest_record = data_list[-1]
        return latest_record

    def _validate_weather_data(self, data: Dict) -> bool:
        """
        Validate that required weather data fields are present and valid.

        Args:
            data: Weather data dictionary

        Returns:
            True if data is valid, False otherwise
        """
        required_fields = ["wind_speed", "wind_gust", "temperature", "timestamp"]

        for field in required_fields:
            if field not in data or data[field] is None:
                logger.warning(f"Missing required field: {field}")
                return False

        # Check if numeric fields are valid numbers
        numeric_fields = ["wind_speed", "wind_gust", "temperature"]
        for field in numeric_fields:
            try:
                float(data[field])
            except (ValueError, TypeError):
                logger.warning(f"Invalid numeric value for {field}: {data[field]}")
                return False

        return True
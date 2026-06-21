"""
Simple test script to verify CLI dashboard functionality.

This script tests the core logic without requiring API access.
"""

from data.data_manager import DataManager
from logic.tarp_analyzer import analyze_tarp_conditions
from logic.wind_chill import calculate_wind_chill


def test_wind_chill():
    """Test wind chill calculations."""
    print("Testing wind chill calculations...")

    # Test cases: (temperature, wind_speed, expected_result)
    test_cases = [
        (10, 4, None),  # No wind chill (wind too low)
        (-5, 15, -10.6),  # Wind chill calculated
        (15, 20, None),  # No wind chill (temp too high)
        (-10, 30, -19.5),  # Wind chill calculated
    ]

    for temp, wind, expected in test_cases:
        result = calculate_wind_chill(temp, wind)
        if expected is None:
            assert result is None, f"Expected None for {temp}°C, {wind} km/h, got {result}"
        else:
            assert abs(result - expected) < 0.1, f"Expected {expected} for {temp}°C, {wind} km/h, got {result}"
        print(f"  ✓ {temp}°C, {wind} km/h → {result}°C")

    print("Wind chill tests passed!\n")


def test_tarp_analysis():
    """Test TARP status analysis with mock data."""
    print("Testing TARP analysis...")

    # Mock weather data
    test_cases = [
        {
            "name": "Normal conditions",
            "data": {"temperature": 5.0, "wind_speed": 10.0, "wind_gust": 12.0},
            "expected_overall": "GREEN"
        },
        {
            "name": "High wind",
            "data": {"temperature": 0.0, "wind_speed": 80.0, "wind_gust": 85.0},
            "expected_overall": "ORANGE"
        },
        {
            "name": "Cold temperature",
            "data": {"temperature": -40.0, "wind_speed": 5.0, "wind_gust": 6.0},
            "expected_overall": "RED"
        },
        {
            "name": "Wind chill emergency",
            "data": {"temperature": -30.0, "wind_speed": 40.0, "wind_gust": 45.0},
            "expected_overall": "RED"
        }
    ]

    for test_case in test_cases:
        result = analyze_tarp_conditions(test_case["data"])
        assert result["overall_status"] == test_case["expected_overall"], \
            f"Expected {test_case['expected_overall']} for {test_case['name']}, got {result['overall_status']}"

        print(f"  ✓ {test_case['name']}: {result['overall_status']} ({result['overall_level']})")

    print("TARP analysis tests passed!\n")


def test_data_manager_initialization():
    """Test that DataManager initializes without errors."""
    print("Testing DataManager initialization...")

    try:
        dm = DataManager()
        print("  ✓ DataManager initialized successfully")
        print(f"  ✓ API URL: {dm.api_url}")
        print(f"  ✓ Station ID: {dm.station_id}")
    except Exception as e:
        print(f"  ✗ DataManager initialization failed: {e}")
        raise

    print("DataManager tests passed!\n")


def test_cli_display():
    """Test CLI display functionality."""
    print("Testing CLI display...")

    try:
        from cli_display import CLIDisplay

        display = CLIDisplay(use_color=False)  # Test without color for CI compatibility

        # Test basic functionality
        display.print_header()
        display.print_info("Test info message")
        display.print_success("Test success message")
        display.print_error("Test error message")

        # Test status card
        test_status = {
            "status": "GREEN",
            "level": "Normal",
            "color": "green"
        }
        display.print_status_card("Test Status", test_status)

        print("  ✓ CLI display tests completed")

    except ImportError:
        print("  ⚠ CLI display test skipped (colorama not available)")
    except Exception as e:
        print(f"  ✗ CLI display test failed: {e}")
        raise

    print("CLI display tests passed!\n")


def main():
    """Run all tests."""
    print("Running CLI Meteo Target Dashboard tests...\n")

    try:
        test_wind_chill()
        test_tarp_analysis()
        test_data_manager_initialization()
        test_cli_display()

        print("🎉 All tests passed! The CLI dashboard logic is working correctly.")
        print("\nNote: This test doesn't verify API connectivity or full CLI interface.")
        print("To test the full application:")
        print("  python cli_dashboard.py --once --show-thresholds")
        print("  python cli_dashboard.py --no-color  # For continuous monitoring")

    except Exception as e:
        print(f"\n❌ Tests failed: {e}")
        raise


if __name__ == "__main__":
    main()
"""
Comprehensive test suite for TARP (Triggered Action Response Plan) deployment levels.

This test suite validates behavior under specific weather conditions, wind chill integration,
and status prioritization for the CLI Meteo Dashboard.
"""
import unittest
import sys

from logic.tarp_analyzer import get_wind_status, get_cold_status, analyze_tarp_conditions
from logic.wind_chill import calculate_wind_chill

class VisualTestResult(unittest.TextTestResult):
    """Custom test result class to display visual indicators (emojis)."""
    
    def startTest(self, test):
        super(unittest.TextTestResult, self).startTest(test)
        if self.showAll:
            self.stream.write(self.getDescription(test))
            self.stream.write(" ... ")
            self.stream.flush()

    def addSuccess(self, test):
        super(unittest.TextTestResult, self).addSuccess(test)
        if self.showAll:
            self.stream.writeln("✅ PASS")
        elif self.dots:
            self.stream.write('.')
            self.stream.flush()

    def addError(self, test, err):
        super(unittest.TextTestResult, self).addError(test, err)
        if self.showAll:
            self.stream.writeln("💥 ERROR")
        elif self.dots:
            self.stream.write('E')
            self.stream.flush()

    def addFailure(self, test, err):
        super(unittest.TextTestResult, self).addFailure(test, err)
        if self.showAll:
            self.stream.writeln("❌ FAIL")
        elif self.dots:
            self.stream.write('F')
            self.stream.flush()

class VisualTestRunner(unittest.TextTestRunner):
    """Custom test runner that uses VisualTestResult."""
    resultclass = VisualTestResult


class TestWindConditions(unittest.TestCase):
    """Test cases for high wind speed conditions and TARP status determination."""
    
    def test_wind_green_level(self):
        """Verify GREEN status (Normal) for wind speeds <= 50 km/h."""
        self.assertEqual(get_wind_status(0)["status"], "GREEN")
        self.assertEqual(get_wind_status(25.5)["status"], "GREEN")
        self.assertEqual(get_wind_status(50)["status"], "GREEN")
        
    def test_wind_yellow_level(self):
        """Verify YELLOW status (Caution) for wind speeds 50.1 to 70 km/h."""
        self.assertEqual(get_wind_status(50.1)["status"], "YELLOW")
        self.assertEqual(get_wind_status(60)["status"], "YELLOW")
        self.assertEqual(get_wind_status(70)["status"], "YELLOW")

    def test_wind_orange_level(self):
        """Verify ORANGE status (Warning) for wind speeds 70.1 to 100 km/h."""
        self.assertEqual(get_wind_status(70.1)["status"], "ORANGE")
        self.assertEqual(get_wind_status(85)["status"], "ORANGE")
        self.assertEqual(get_wind_status(100)["status"], "ORANGE")

    def test_wind_red_level(self):
        """Verify RED status (Danger) for wind speeds > 100 km/h."""
        self.assertEqual(get_wind_status(100.1)["status"], "RED")
        self.assertEqual(get_wind_status(120)["status"], "RED")


class TestTemperatureConditions(unittest.TestCase):
    """Test cases for elevated/low temperature conditions (without wind chill)."""
    
    def test_cold_green_level(self):
        """Verify GREEN status for temperatures > -25°C."""
        self.assertEqual(get_cold_status(0)["status"], "GREEN")
        self.assertEqual(get_cold_status(-10)["status"], "GREEN")
        self.assertEqual(get_cold_status(-24.9)["status"], "GREEN")

    def test_cold_yellow_level(self):
        """Verify YELLOW status for temperatures between -25°C and -35°C."""
        self.assertEqual(get_cold_status(-25)["status"], "YELLOW")
        self.assertEqual(get_cold_status(-30)["status"], "YELLOW")
        self.assertEqual(get_cold_status(-34.9)["status"], "YELLOW")

    def test_cold_orange_level(self):
        """Verify ORANGE status for temperatures between -35°C and -45°C."""
        self.assertEqual(get_cold_status(-35)["status"], "ORANGE")
        self.assertEqual(get_cold_status(-40)["status"], "ORANGE")
        self.assertEqual(get_cold_status(-44.9)["status"], "ORANGE")

    def test_cold_red_level(self):
        """Verify RED status for temperatures <= -45°C."""
        self.assertEqual(get_cold_status(-45)["status"], "RED")
        self.assertEqual(get_cold_status(-55)["status"], "RED")


class TestWindChillIntegration(unittest.TestCase):
    """Test cases for wind chill calculations integrating wind speed and temperature."""
    
    def test_wind_chill_not_applied_low_wind(self):
        """Verify wind chill is ignored when wind speed is too low (<= 4.8 km/h)."""
        result = get_cold_status(-20, 4.0)
        self.assertFalse(result["used_wind_chill"])
        self.assertEqual(result["effective_temp"], -20)
        self.assertEqual(result["status"], "GREEN")

    def test_wind_chill_not_applied_high_temp(self):
        """Verify wind chill is ignored when temperature is too high (> 10°C)."""
        result = get_cold_status(15, 20)
        self.assertFalse(result["used_wind_chill"])
        self.assertEqual(result["effective_temp"], 15)
        self.assertEqual(result["status"], "GREEN")

    def test_wind_chill_pushes_to_yellow(self):
        """Verify wind chill correctly pushes a GREEN temperature to a YELLOW TARP level."""
        # Air temp alone (-20°C) is GREEN, but with 20km/h wind it's ~ -30.5°C (YELLOW)
        result = get_cold_status(-20, 20)
        self.assertTrue(result["used_wind_chill"])
        self.assertLessEqual(result["effective_temp"], -25)
        self.assertGreater(result["effective_temp"], -35)
        self.assertEqual(result["status"], "YELLOW")

    def test_wind_chill_pushes_to_orange(self):
        """Verify wind chill correctly pushes a YELLOW temperature to an ORANGE TARP level."""
        # Air temp alone (-25°C) is YELLOW, but with 30km/h wind it's ~ -39.1°C (ORANGE)
        result = get_cold_status(-25, 30)
        self.assertTrue(result["used_wind_chill"])
        self.assertLessEqual(result["effective_temp"], -35)
        self.assertGreater(result["effective_temp"], -45)
        self.assertEqual(result["status"], "ORANGE")

    def test_wind_chill_pushes_to_red(self):
        """Verify wind chill correctly pushes an ORANGE temperature to a RED TARP level."""
        # Air temp alone (-35°C) is ORANGE, but with 40km/h wind it's ~ -54.3°C (RED)
        result = get_cold_status(-35, 40)
        self.assertTrue(result["used_wind_chill"])
        self.assertLessEqual(result["effective_temp"], -45)
        self.assertEqual(result["status"], "RED")


class TestTarpPrioritization(unittest.TestCase):
    """Test cases for verifying TARP status prioritization when combining indicators."""
    
    def test_wind_takes_priority(self):
        """Verify system selects wind TARP level when it is more severe than cold TARP."""
        # Wind is ORANGE (80 km/h), Cold is GREEN (0°C)
        data = {"wind_speed": 80, "temperature": 0}
        result = analyze_tarp_conditions(data)
        
        self.assertEqual(result["overall_status"], "ORANGE")
        self.assertEqual(result["wind"]["status"], "ORANGE")
        self.assertEqual(result["cold"]["status"], "GREEN")

    def test_cold_takes_priority(self):
        """Verify system selects cold TARP level when it is more severe than wind TARP."""
        # Wind is YELLOW (60 km/h), Cold is RED (-40°C air -> colder with wind)
        data = {"wind_speed": 60, "temperature": -40}
        result = analyze_tarp_conditions(data)
        
        self.assertEqual(result["overall_status"], "RED")
        self.assertEqual(result["wind"]["status"], "YELLOW")
        self.assertEqual(result["cold"]["status"], "RED")

    def test_equal_priority_conflict(self):
        """Verify system behavior when both indicators suggest the same severity level."""
        # Wind is ORANGE (80 km/h), Cold is ORANGE (~ -38°C)
        data = {"wind_speed": 80, "temperature": -20} 
        # Wait, at -20°C and 80km/h wind: wind chill is ~ -37.5°C -> ORANGE
        result = analyze_tarp_conditions(data)
        
        self.assertEqual(result["overall_status"], "ORANGE")
        self.assertEqual(result["wind"]["status"], "ORANGE")
        self.assertEqual(result["cold"]["status"], "ORANGE")

    def test_all_clear(self):
        """Verify system returns GREEN when all conditions are normal."""
        data = {"wind_speed": 10, "temperature": 5}
        result = analyze_tarp_conditions(data)
        
        self.assertEqual(result["overall_status"], "GREEN")
        self.assertEqual(result["wind"]["status"], "GREEN")
        self.assertEqual(result["cold"]["status"], "GREEN")

    def test_wind_gust_takes_priority(self):
        """Verify system uses wind_gust for wind TARP level if it is higher than wind_speed."""
        # Wind speed is GREEN (45.4 km/h), but wind gust is YELLOW (64.8 km/h)
        data = {"wind_speed": 45.4, "wind_gust": 64.8, "temperature": 5}
        result = analyze_tarp_conditions(data)
        
        self.assertEqual(result["overall_status"], "YELLOW")
        self.assertEqual(result["wind"]["status"], "YELLOW")
        self.assertEqual(result["cold"]["status"], "GREEN")


if __name__ == '__main__':
    import sys
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
    print("\n🌪️  TARP LEVEL DEPLOYMENT TESTS 🌡️\n" + "="*40 + "\n")
    unittest.main(testRunner=VisualTestRunner(verbosity=2))

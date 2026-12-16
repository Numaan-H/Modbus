import unittest
from meter_helper import calculate_power
from meter_server import MeterSimulator

class TestPowerCalculation(unittest.TestCase):

    def test_power_at_10_amps(self):
        self.assertEqual(calculate_power(230.0, 10.0), 2300.0)

    def test_power_at_5_amps(self):
        self.assertEqual(calculate_power(230.0, 5.0), 1150.0)

class TestCurrentCycle(unittest.TestCase):

    def setUp(self):
        self.meter = MeterSimulator()

    def test_current_changes_with_elapsed_time(self):
        test_cases = [
            (0, 5.0),
            (4, 5.0),
            (5, 10.0),
            (9, 10.0),
            (10, 15.0),
            (14, 15.0),
            (15, 5.0),
            (20, 10.0),
        ]

        for elapsed, expected_current in test_cases:
            with self.subTest(elapsed=elapsed):
                actual = self.meter.current_for_elapsed(elapsed)
                self.assertEqual(actual, expected_current)

if __name__ == "__main__":
    unittest.main()
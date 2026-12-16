"""Small unit tests to extend during the project."""

import unittest

from meter_server import MeterSimulator
from read_meter import decode_voltage


class EncodingTests(unittest.TestCase):
    def test_known_voltage_words(self):
        self.assertEqual(decode_voltage([0x4366, 0x0000]), 230.0)

    def test_zero(self):
        self.assertEqual(decode_voltage([0, 0]), 0.0)

    def test_decimal_value(self):
        self.assertAlmostEqual(decode_voltage([0x4366, 0x3334]), 230.2, places=3)

    def test_wrong_word_count(self):
        for words in ([], [0], [0, 0, 0]):
            with self.subTest(words=words), self.assertRaises(ValueError):
                decode_voltage(words)

    def test_actual_driver_encoding(self):
        device = MeterSimulator().device()
        self.assertEqual(device.id, 1)
        self.assertEqual(device.simdata[0].build_registers(False), [17254, 0])


if __name__ == "__main__":
    unittest.main()

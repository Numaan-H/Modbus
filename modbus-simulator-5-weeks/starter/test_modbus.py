import socket
import unittest

from pymodbus.client import ModbusTcpClient
from meter_helper import VOLTAGE_ADDRESS, FLOAT32_REGISTER_COUNT, decode_float32


class TestFailedConnection(unittest.TestCase):

    def test_connection_to_unused_port_fails(self):
        # Find a local port where no server is listening.
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            unused_port = probe.getsockname()[1]

        client = ModbusTcpClient(
            "127.0.0.1",
            port=unused_port,
            timeout=1,
            retries=0,
        )

        try:
            self.assertFalse(client.connect())
        finally:
            client.close()


class TestMeterServerErrors(unittest.TestCase):

    def setUp(self):
        self.client = ModbusTcpClient(
            "127.0.0.1",
            port=1502,
            timeout=2,
            retries=0,
        )

        if not self.client.connect():
            self.fail("Start meter_server.py before running this test.")

    def tearDown(self):
        self.client.close()

    def test_unsupported_address_returns_error(self):
        result = self.client.read_input_registers(
            3, count=1, device_id=1
        )

        self.assertTrue(result.isError())

    def test_write_does_not_change_voltage(self):
        before = self.client.read_input_registers(
            VOLTAGE_ADDRESS,
            count=FLOAT32_REGISTER_COUNT,
            device_id=1,
        )
        self.assertFalse(before.isError())

        before_voltage = decode_float32(before.registers)

        write_result = self.client.write_register(
            VOLTAGE_ADDRESS,
            1234,
            device_id=1,
        )

        self.assertTrue(write_result.isError())

        after = self.client.read_input_registers(
            VOLTAGE_ADDRESS,
            count=FLOAT32_REGISTER_COUNT,
            device_id=1,
        )
        self.assertFalse(after.isError())

        after_voltage = decode_float32(after.registers)

        self.assertAlmostEqual(before_voltage, 230.0)
        self.assertAlmostEqual(after_voltage, before_voltage)


if __name__ == "__main__":
    unittest.main()
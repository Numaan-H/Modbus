"""Loopback checks; start a separate example server, then always stop it."""

from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest

from pymodbus.client import ModbusTcpClient

from read_meter import decode_voltage


class ConnectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        # Let the OS choose a free, unprivileged port for these tests.
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            cls.port = probe.getsockname()[1]
        cls.process = None
        cls.addClassCleanup(cls.stop_server)
        cls.start_server()

    @classmethod
    def start_server(cls):
        cls.process = subprocess.Popen(
            [sys.executable, "meter_server.py", "--port", str(cls.port)],
            cwd=cls.root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            if cls.process.poll() is not None:
                raise RuntimeError("Example server exited before it was ready.")
            try:
                with socket.create_connection(("127.0.0.1", cls.port), timeout=0.2):
                    return
            except OSError:
                time.sleep(0.05)
        raise RuntimeError("Example server did not start within eight seconds.")

    @classmethod
    def stop_server(cls):
        if cls.process is not None:
            cls.process.terminate()
            try:
                cls.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                cls.process.kill()
                cls.process.wait(timeout=3)
            cls.process = None

    def client(self):
        client = ModbusTcpClient("127.0.0.1", port=self.port, timeout=1, retries=0)
        self.addCleanup(client.close)
        self.assertTrue(client.connect())
        return client

    def test_voltage_over_tcp(self):
        client = self.client()
        for _ in range(3):
            response = client.read_input_registers(0, count=2, device_id=1)
            self.assertFalse(response.isError())
            self.assertEqual(decode_voltage(response.registers), 230.0)

    def test_unmapped_address_is_not_a_measurement(self):
        response = self.client().read_input_registers(6, count=2, device_id=1)
        self.assertTrue(response.isError())

    def test_holding_read_does_not_alias_input(self):
        response = self.client().read_holding_registers(0, count=2, device_id=1)
        self.assertTrue(response.isError())

    def test_write_cannot_change_voltage(self):
        client = self.client()
        self.assertTrue(client.write_register(0, 0, device_id=1).isError())
        response = client.read_input_registers(0, count=2, device_id=1)
        self.assertEqual(decode_voltage(response.registers), 230.0)

    def test_unknown_unit_does_not_return_unit_one(self):
        response = self.client().read_input_registers(0, count=2, device_id=2)
        self.assertTrue(response.isError())

    def test_client_program(self):
        result = subprocess.run(
            [sys.executable, "read_meter.py", "--port", str(self.port)],
            cwd=self.root, capture_output=True, text=True, timeout=6,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Raw registers: [17254, 0]", result.stdout)
        self.assertIn("Voltage: 230.0 V", result.stdout)

    def test_server_restart_and_reconnect(self):
        self.stop_server()
        try:
            result = subprocess.run(
                [sys.executable, "read_meter.py", "--port", str(self.port)],
                cwd=self.root, capture_output=True, text=True, timeout=6,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Cannot connect", result.stdout)
            self.assertNotIn("Voltage:", result.stdout)
        finally:
            self.start_server()
        response = self.client().read_input_registers(0, count=2, device_id=1)
        self.assertEqual(decode_voltage(response.registers), 230.0)


if __name__ == "__main__":
    unittest.main()

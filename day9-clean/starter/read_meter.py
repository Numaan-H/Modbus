"""Read voltage once from the local example server."""

import argparse
import time
from datetime import datetime
from pymodbus.client import ModbusTcpClient
from pymodbus.exceptions import ModbusException
from meter_helper import calculate_power
from meter_helper import (
    VOLTAGE_ADDRESS,
    CURRENT_ADDRESS,
    POWER_ADDRESS,
    FLOAT32_REGISTER_COUNT,
    decode_float32,
)




def main(port=1502):
    client = ModbusTcpClient(
        "127.0.0.1",
        port=port,
        timeout=2,
        retries=0
    )

    try:
        while True:
            try:
                # Check the connection
                if not client.connected:
                    if not client.connect():
                        print("Meter unavailable - retrying in 2 seconds.")
                        time.sleep(2)
                        continue

                # Read the three measurements
                result = client.read_input_registers(VOLTAGE_ADDRESS, count=FLOAT32_REGISTER_COUNT, device_id=1)
                current_result = client.read_input_registers(CURRENT_ADDRESS, count=FLOAT32_REGISTER_COUNT, device_id=1)
                power_result = client.read_input_registers(POWER_ADDRESS, count=FLOAT32_REGISTER_COUNT, device_id=1)

                # Check all responses before decoding
                if (result.isError() or
                    current_result.isError() or
                    power_result.isError()):

                    print("Meter unavailable - Modbus read failed.")
                    client.close()
                    time.sleep(2)
                    continue

                # Print fresh readings
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                print(
                    f"[{timestamp}] "
                    f"Voltage: {decode_float32(result.registers):.1f} V | "
                    f"Current: {decode_float32(current_result.registers):.1f} A | "
                    f"Power: {decode_float32(power_result.registers):.1f} W"
                    )

                time.sleep(1)

            except (ModbusException, OSError) as exc:
                print(f"Meter unavailable: {exc}")
                client.close()
                time.sleep(2)

    except KeyboardInterrupt:
        print("\nMeter reader stopped.")
        return 0

    finally:
        client.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=1502)
    raise SystemExit(main(parser.parse_args().port))

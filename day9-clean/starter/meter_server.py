"""A local, read-only meter example: one voltage value, no hardware access."""
import argparse
from dataclasses import dataclass, field
import time
from pymodbus.constants import ExcCodes
from pymodbus.server import StartTcpServer
from pymodbus.simulator import DataType, SimData, SimDevice
from meter_helper import (
    VOLTAGE_ADDRESS,
    CURRENT_ADDRESS,
    POWER_ADDRESS,
    FLOAT32_REGISTER_COUNT,
    calculate_power,
    float_to_registers,
)

@dataclass
class MeterSimulator:
    voltage: float = 230.0
    current: float = field(init=False)
    start_time: float = field(init=False)

    
    async def input_reads_only(
        self,
        function_code,
        start_address,
        address,
        count,
        current_registers,
        set_values,
    ):
        if function_code != 4:
            return ExcCodes.ILLEGAL_FUNCTION

        elapsed_seconds = time.monotonic() - self.start_time

        self.current = self.current_for_elapsed(elapsed_seconds)

        power_value = calculate_power(self.voltage, self.current)

        current_words = float_to_registers(self.current)
        power_words = float_to_registers(power_value)

        for register_address, words in (
            (CURRENT_ADDRESS, current_words),
            (POWER_ADDRESS, power_words),
        ):
            index = register_address - start_address

            if 0 <= index and index + FLOAT32_REGISTER_COUNT <= len(current_registers):
                current_registers[index:index + FLOAT32_REGISTER_COUNT] = words

        return None
    
    
    def current_for_elapsed(self, elapsed_seconds):
        step = int(elapsed_seconds // 5) % 3

        currents = [5.0, 10.0, 15.0]

        return currents[step]
    
    
    def device(self):
        voltage_register = SimData(
            address=VOLTAGE_ADDRESS, values=self.voltage,
            datatype=DataType.FLOAT32, readonly=True,
        )
        current_register = SimData(
                        address=CURRENT_ADDRESS, values=self.current,
                        datatype=DataType.FLOAT32, readonly=True,
                    )
        power_value = calculate_power(self.voltage, self.current)
        power_register = SimData(
            address=POWER_ADDRESS, values=power_value,
            datatype=DataType.FLOAT32, readonly=True,
            )
        return SimDevice(
            id=1, simdata=[voltage_register, current_register, power_register], action=self.input_reads_only,
        )

    def run(self, port=1502):
        print(f"Starting meter on 127.0.0.1:{port}; unit 1; Ctrl+C to stop.", flush=True)
        StartTcpServer(context=self.device(), address=("127.0.0.1", port))


    def __post_init__(self):
        self.start_time = time.monotonic()
        self.current = self.current_for_elapsed(0.0)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=1502)
    args = parser.parse_args()
    try:
        MeterSimulator().run(args.port)
    except KeyboardInterrupt:
        pass

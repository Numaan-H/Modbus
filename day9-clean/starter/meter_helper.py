import struct

# Register addresses shared by the server and client.
VOLTAGE_ADDRESS = 0
CURRENT_ADDRESS = 6
POWER_ADDRESS = 12

FLOAT32_REGISTER_COUNT = 2


def calculate_power(voltage, current):
    """Calculate simplified active power in watts."""
    return voltage * current


def float_to_registers(value):
    """Encode a FLOAT32 as two high-word-first 16-bit registers."""
    return list(struct.unpack(">HH", struct.pack(">f", value)))


def decode_float32(registers):
    """Decode two high-word-first registers into a FLOAT32."""
    if len(registers) != FLOAT32_REGISTER_COUNT:
        raise ValueError("FLOAT32 needs exactly two registers.")

    return struct.unpack(">f", struct.pack(">HH", *registers))[0]
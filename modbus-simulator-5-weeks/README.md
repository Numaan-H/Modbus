Overview

A local Modbus TCP meter simulator that provides voltage, current and active power readings.

Voltage is held at 230.0 V. Current cycles through 5.0 A, 10.0 A and 15.0 A every five seconds. Active power is calculated using voltage multiplied by current.

Requirements

- Windows with PowerShell
- Python 3.11
- PyModbus 3.16.2

Installation

Open PowerShell in the project folder.

Create a virtual environment:

```powershell
py -3.11 -m venv .venv
```

Install the dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Running the meter

Open two PowerShell terminals in the project folder.

Terminal 1 – Start the server:

```powershell
.\.venv\Scripts\python.exe .\starter\meter_server.py
```

Terminal 2 – Start the client:

```powershell
.\.venv\Scripts\python.exe .\starter\read_meter.py
```

The client polls once per second and displays timestamped voltage, current and power readings. It attempts to reconnect if the server becomes unavailable.

Press Ctrl+C to stop either program.

Running the tests

Run the power calculation and current cycle tests:

```powershell
.\.venv\Scripts\python.exe .\starter\test_power.py
```

For the Modbus integration tests, start the server in another terminal first, then run:

```powershell
.\.venv\Scripts\python.exe .\starter\test_modbus.py
```

Expected readings

| Voltage | Current | Power |
|---|---:|---:|
| 230.0 V | 5.0 A | 1150.0 W |
| 230.0 V | 10.0 A | 2300.0 W |
| 230.0 V | 15.0 A | 3450.0 W |

The current changes every five seconds and the sequence repeats.

Day 9 – Verification Record

Environment
- Operating system: Windows 10 Home
- Windows version: 2009
- OS build: 26300
- Python version: 3.11.9
- PyModbus version: 3.16.2

Test results
- Fresh folder installation: Passed
- Fresh virtual environment: Passed
- Power and current-cycle tests: 3 passed
- Modbus integration tests: 3 passed
- Ten-minute meter and client run: Completed
- Voltage, current and power readings: Correct
- Server and client shutdown: Completed
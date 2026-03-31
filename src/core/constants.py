from enum import Enum

# Machine identifiers
MACHINES = ["machine_a", "machine_b", "machine_c"]

# Sensor types per machine
SENSOR_TYPES = {
    "machine_a": "temperature",
    "machine_b": "pressure",
    "machine_c": "vibration",
}

# Normal operating ranges (min, max)
NORMAL_RANGES = {
    "temperature": (60.0, 90.0),   # Celsius
    "pressure":    (1.0, 5.0),     # Bar
    "vibration":   (0.1, 1.5),     # mm/s RMS
}

# Fault ranges (injected anomalies go outside these)
FAULT_RANGES = {
    "temperature": (100.0, 130.0),
    "pressure":    (7.0, 10.0),
    "vibration":   (3.0, 6.0),
}

# Severity thresholds (Z-score)
Z_WARN     = 2.0
Z_CRITICAL = 3.5


class Severity(str, Enum):
    NORMAL   = "normal"
    WARNING  = "warning"
    CRITICAL = "critical"


# WebSocket broadcast topic
WS_TOPIC = "stream"
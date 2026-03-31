from src.core.constants import MACHINES, SENSOR_TYPES


def is_valid_machine(machine_id: str) -> bool:
    return machine_id in MACHINES


def is_valid_sensor(sensor_type: str) -> bool:
    return sensor_type in set(SENSOR_TYPES.values())


def is_valid_value(value: float) -> bool:
    return isinstance(value, (int, float)) and not (value != value)  # NaN check
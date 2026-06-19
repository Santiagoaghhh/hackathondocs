ROUTES = {
    "P10": {
        "name": "Palenque - Centro",
        "capacity": 40,
        "frequency_min": 8,
        "alternative": "RD15",
    },
    "RD15": {
        "name": "Real de Minas - Cabecera",
        "capacity": 45,
        "frequency_min": 10,
        "alternative": "P10",
    },
    "M30": {
        "name": "Morrorico - Lagos",
        "capacity": 38,
        "frequency_min": 12,
        "alternative": "T5",
    },
    "T5": {
        "name": "Terminal - UIS",
        "capacity": 50,
        "frequency_min": 6,
        "alternative": "M30",
    },
}

OVERFLOW_THRESHOLD = 0.85   # 85% → warning
CRITICAL_THRESHOLD = 1.0    # 100% → critical alert + agent fires


def get_route(route_id: str) -> dict:
    return ROUTES.get(route_id, ROUTES["P10"])


def get_status(count: int, capacity: int) -> str:
    ratio = count / capacity
    if ratio >= CRITICAL_THRESHOLD:
        return "critical"
    elif ratio >= OVERFLOW_THRESHOLD:
        return "warning"
    return "normal"


def get_occupancy_pct(count: int, capacity: int) -> float:
    return round((count / capacity) * 100, 1)

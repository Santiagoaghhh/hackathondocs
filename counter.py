"""
Person counter for MetroEye.

The demo always works: if Moondream or an image is unavailable, it falls back to
realistic simulated counts.
"""

import os
import random
from datetime import datetime
from pathlib import Path

try:
    from dotenv import load_dotenv
except Exception:
    def load_dotenv():
        return False

try:
    from PIL import Image
except Exception:
    Image = None

load_dotenv()

MOONDREAM_PROMPT = (
    "How many people are waiting at this bus stop? "
    "Answer with just a number and nothing else."
)

_model = None


def _load_moondream():
    try:
        import moondream as md

        api_key = os.getenv("MOONDREAM_API_KEY")
        return md.vl(api_key=api_key) if api_key else md.vl()
    except Exception as exc:
        print(f"[counter] Moondream unavailable: {exc}. Using simulation.")
        return None


def count_people(image_path: str | None) -> int:
    """Count people in an image, falling back to a simulated count."""
    global _model

    if not image_path or Image is None:
        return _simulate_count()

    try:
        if _model is None:
            _model = _load_moondream()
        if _model is None:
            return _simulate_count()

        image = Image.open(image_path)
        result = _model.query(image, MOONDREAM_PROMPT)
        answer = result.get("answer", "") if isinstance(result, dict) else str(result)

        import re

        numbers = re.findall(r"\d+", answer)
        return int(numbers[0]) if numbers else _simulate_count()
    except Exception as exc:
        print(f"[counter] Count failed: {exc}. Using simulation.")
        return _simulate_count()


def _simulate_count() -> int:
    """Weighted counts: normal, warning, critical."""
    return random.choices(
        population=[
            random.randint(14, 28),
            random.randint(34, 39),
            random.randint(42, 55),
        ],
        weights=[0.25, 0.30, 0.45],
        k=1,
    )[0]


def simulate_frame(route_id: str = "P10", count: int | None = None) -> dict:
    samples_dir = Path(__file__).parent / "data" / "samples"
    images = list(samples_dir.glob("*.jpg")) + list(samples_dir.glob("*.png"))
    image_path = str(random.choice(images)) if images else None
    return build_event(image_path=image_path, route_id=route_id, count=count, simulated=True)


def build_event(
    image_path: str | None,
    route_id: str,
    count: int | None = None,
    stop: str = "Estacion Provenza",
    simulated: bool = False,
) -> dict:
    try:
        from utils.routes import get_route, get_status, get_occupancy_pct
    except Exception:
        from routes import get_route, get_status, get_occupancy_pct

    route = get_route(route_id)
    count = count if count is not None else count_people(image_path)
    capacity = route["capacity"]

    return {
        "route_id": route_id,
        "route_name": route["name"],
        "stop": stop,
        "count": count,
        "capacity": capacity,
        "frequency_min": route.get("frequency_min"),
        "occupancy_pct": get_occupancy_pct(count, capacity),
        "status": get_status(count, capacity),
        "image_path": image_path,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "simulated": simulated or image_path is None,
        "alternative_route": route.get("alternative"),
    }

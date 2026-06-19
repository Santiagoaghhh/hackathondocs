"""
Optional FiftyOne annotator.

The hackathon demo should not fail if FiftyOne is not installed. When available,
this module creates a small dataset with occupancy metadata.
"""

from pathlib import Path

try:
    import fiftyone as fo
except Exception:
    fo = None

try:
    from utils.logger import logger
except Exception:
    from logger import logger


def annotate_and_display(event: dict):
    if fo is None:
        logger.warning("[FiftyOne] Not installed. Skipping visual dataset.")
        return {
            "status": "skipped",
            "reason": "fiftyone_not_installed",
            "event": event,
        }

    dataset_name = f"metroeye_{event['route_id']}_{event['timestamp'][:10]}"
    if dataset_name in fo.list_datasets():
        fo.delete_dataset(dataset_name)

    dataset = fo.Dataset(dataset_name)
    sample = _create_sample(event)
    sample["route"] = fo.Classification(label=event["route_id"])
    sample["route_name"] = fo.Classification(label=event["route_name"])
    sample["occupancy_status"] = fo.Classification(
        label=event["status"],
        confidence=min(event["occupancy_pct"] / 100, 1.0),
    )
    sample["person_count"] = event["count"]
    sample["capacity"] = event["capacity"]
    sample["occupancy_pct"] = event["occupancy_pct"]
    sample["timestamp"] = event["timestamp"]
    sample["crowd_detection"] = fo.Detections(
        detections=[
            fo.Detection(
                label=f"{event['count']} personas - {event['occupancy_pct']}% ocupacion",
                bounding_box=[0.1, 0.3, 0.8, 0.5],
            )
        ]
    )

    dataset.add_sample(sample)
    dataset.save()
    logger.info(f"[FiftyOne] Dataset created: {dataset_name}")
    return dataset


def launch_app(dataset):
    if fo is None or isinstance(dataset, dict):
        return None

    session = fo.launch_app(dataset, auto=False)
    logger.info(f"[FiftyOne] App URL: {session.url}")
    return session


def _create_sample(event: dict):
    if event.get("image_path") and Path(event["image_path"]).exists():
        return fo.Sample(filepath=event["image_path"])
    return _create_placeholder_sample(event)


def _create_placeholder_sample(event: dict):
    from PIL import Image, ImageDraw
    import tempfile

    img = Image.new("RGB", (800, 600), color=(30, 30, 40))
    draw = ImageDraw.Draw(img)
    status_colors = {
        "normal": (0, 200, 80),
        "warning": (255, 170, 0),
        "critical": (255, 60, 60),
    }
    color = status_colors.get(event["status"], (220, 220, 220))
    bar_width = min(int((event["occupancy_pct"] / 100) * 600), 600)

    draw.text((100, 80), f"Ruta {event['route_id']}", fill=(255, 255, 255))
    draw.text((100, 130), event["route_name"], fill=(180, 180, 180))
    draw.text((100, 220), f"{event['count']} personas esperando", fill=color)
    draw.text((100, 270), f"Capacidad: {event['capacity']}", fill=(180, 180, 180))
    draw.text((100, 320), f"Ocupacion: {event['occupancy_pct']}%", fill=color)
    draw.rectangle([100, 400, 700, 440], outline=(120, 120, 120), width=2)
    draw.rectangle([100, 400, 100 + bar_width, 440], fill=color)

    tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
    img.save(tmp.name)
    return fo.Sample(filepath=tmp.name)

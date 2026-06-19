"""
Create a tiny FiftyOne dataset for the MetroEye plugin demo.
"""

from pathlib import Path
import os
import tempfile


COUNTS = [24, 40, 61]


def configure_local_fiftyone(project_dir: Path):
    local_dir = project_dir / ".fiftyone"
    cache_dir = project_dir / ".cache"
    os.environ.setdefault("FIFTYONE_DATABASE_DIR", str(local_dir / "var" / "lib" / "mongo"))
    os.environ.setdefault("FIFTYONE_PLUGINS_DIR", str(local_dir / "plugins"))
    os.environ.setdefault("FIFTYONE_DEFAULT_DATASET_DIR", str(local_dir / "datasets"))
    os.environ.setdefault("MPLCONFIGDIR", str(cache_dir / "matplotlib"))
    for path in [
        Path(os.environ["FIFTYONE_DATABASE_DIR"]),
        Path(os.environ["FIFTYONE_PLUGINS_DIR"]),
        Path(os.environ["FIFTYONE_DEFAULT_DATASET_DIR"]),
        Path(os.environ["MPLCONFIGDIR"]),
    ]:
        path.mkdir(parents=True, exist_ok=True)


def main():
    project_dir = Path(__file__).parent
    configure_local_fiftyone(project_dir)

    try:
        import fiftyone as fo
        from PIL import Image, ImageDraw
    except Exception as exc:
        print("FiftyOne demo dependencies are missing.")
        print(f"Import error: {exc}")
        print("Install with: pip install fiftyone Pillow")
        return 1

    dataset_name = "metroeye_plugin_demo"
    if dataset_name in fo.list_datasets():
        fo.delete_dataset(dataset_name)

    dataset = fo.Dataset(dataset_name)
    dataset.persistent = True
    image_paths = _create_placeholder_images()

    for index, (path, count) in enumerate(zip(image_paths, COUNTS), start=1):
        sample = fo.Sample(filepath=str(path))
        sample["person_count"] = count
        sample["scenario"] = ["normal", "warning", "critical"][index - 1]
        dataset.add_sample(sample)

    dataset.save()
    print(f"Created FiftyOne dataset: {dataset.name}")
    print("Next:")
    print("1. python install_fiftyone_plugin.py")
    print("2. run_fiftyone_app.bat")
    print("3. Run operator: @metroeye/occupancy/analyze_occupancy")
    return 0


def _create_placeholder_images():
    from PIL import Image, ImageDraw

    out_dir = Path(tempfile.gettempdir()) / "metroeye_fiftyone_demo"
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []

    for index, count in enumerate(COUNTS, start=1):
        path = out_dir / f"metroeye_stop_{index}.jpg"
        img = Image.new("RGB", (900, 600), color=(28, 31, 38))
        draw = ImageDraw.Draw(img)
        draw.text((80, 60), "MetroEye FiftyOne Plugin Demo", fill=(255, 255, 255))
        draw.text((80, 120), f"Detected passengers: {count}", fill=(255, 210, 80))
        for i in range(count):
            x = 70 + (i % 18) * 45
            y = 230 + (i // 18) * 70
            draw.ellipse([x, y, x + 18, y + 18], fill=(230, 210, 170))
            draw.line([x + 9, y + 18, x + 9, y + 48], fill=(180, 190, 210), width=3)
        img.save(path)
        paths.append(path)

    return paths


if __name__ == "__main__":
    raise SystemExit(main())

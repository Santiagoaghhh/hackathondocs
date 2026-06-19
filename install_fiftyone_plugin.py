"""
Install the local MetroEye FiftyOne plugin into FiftyOne's plugins directory.
"""

from pathlib import Path
import os
import shutil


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
    except Exception as exc:
        print("FiftyOne is not installed in this Python environment.")
        print(f"Import error: {exc}")
        print("Install it with: pip install fiftyone")
        return 1

    source = project_dir / "plugins" / "metroeye_occupancy"
    target = Path(fo.config.plugins_dir) / "metroeye_occupancy"

    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target)

    print(f"Installed MetroEye plugin at: {target}")
    print("Restart FiftyOne App, then run operator: @metroeye/occupancy/analyze_occupancy")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

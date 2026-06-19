"""
data/generate_samples.py
Downloads free-use bus stop images for demo mode.
Run once before the hackathon demo.
"""

import os
import requests
from pathlib import Path

SAMPLES_DIR = Path(__file__).parent / "samples"
SAMPLES_DIR.mkdir(exist_ok=True)

# Unsplash free-to-use bus stop images (no API key needed for direct links)
SAMPLE_URLS = [
    ("stop_01.jpg", "https://images.unsplash.com/photo-1570125909232-eb263c188f7e?w=800&q=80"),
    ("stop_02.jpg", "https://images.unsplash.com/photo-1544620347-c4fd4a3d5957?w=800&q=80"),
    ("stop_03.jpg", "https://images.unsplash.com/photo-1615460549969-36fa19521a4f?w=800&q=80"),
]


def download_samples():
    print("Descargando imágenes de muestra...")
    for filename, url in SAMPLE_URLS:
        dest = SAMPLES_DIR / filename
        if dest.exists():
            print(f"  ✓ {filename} ya existe")
            continue
        try:
            r = requests.get(url, timeout=10)
            r.raise_for_status()
            dest.write_bytes(r.content)
            print(f"  ✓ Descargado {filename}")
        except Exception as e:
            print(f"  ✗ Error descargando {filename}: {e}")

    # Generate synthetic placeholder if no images downloaded
    existing = list(SAMPLES_DIR.glob("*.jpg")) + list(SAMPLES_DIR.glob("*.png"))
    if not existing:
        print("  Generando imágenes placeholder...")
        _generate_placeholders()


def _generate_placeholders():
    from PIL import Image, ImageDraw
    import random

    for i in range(1, 4):
        img = Image.new("RGB", (800, 600), color=(random.randint(20, 60),) * 3)
        draw = ImageDraw.Draw(img)
        # Draw stick figures to simulate a crowd
        for j in range(random.randint(15, 50)):
            x = random.randint(50, 750)
            y = random.randint(200, 500)
            draw.ellipse([x-8, y-20, x+8, y], fill=(200, 180, 150))  # head
            draw.line([x, y, x, y+30], fill=(180, 160, 140), width=3)  # body
        dest = SAMPLES_DIR / f"stop_0{i}.jpg"
        img.save(dest)
        print(f"  ✓ Placeholder generado: {dest.name}")


if __name__ == "__main__":
    download_samples()
    print(f"\nListo. Imágenes en: {SAMPLES_DIR}")

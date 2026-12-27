"""Download the images listed in cartons.csv and write them as a YOLO dataset in data/carton."""

import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path(__file__).with_name("cartons.csv")
DATASET = ROOT / "data" / "carton"
IMAGES_URL = "https://open-images-dataset.s3.amazonaws.com"


def yolo_labels(boxes: str) -> str:
    """Turn "x1 y1 x2 y2;..." into YOLO lines: class, center x, center y, width, height."""
    lines = []
    for box in filter(None, boxes.split(";")):
        x1, y1, x2, y2 = map(float, box.split())
        lines.append(f"0 {(x1 + x2) / 2:.6f} {(y1 + y2) / 2:.6f} {x2 - x1:.6f} {y2 - y1:.6f}\n")
    return "".join(lines)


def save(client: httpx.Client, row: dict[str, str]):
    name = row["image"].split("/")[1]
    label = DATASET / "labels" / row["split"] / f"{name}.txt"
    label.write_text(yolo_labels(row["boxes"]))
    image = DATASET / "images" / row["split"] / f"{name}.jpg"
    if image.exists():
        return
    response = client.get(f"{IMAGES_URL}/{row['image']}.jpg")
    response.raise_for_status()
    part = image.with_suffix(".part")  # so an interrupted download is never taken as complete
    part.write_bytes(response.content)
    part.replace(image)


def main():
    with MANIFEST.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for split in ("train", "val"):
        (DATASET / "images" / split).mkdir(parents=True, exist_ok=True)
        (DATASET / "labels" / split).mkdir(parents=True, exist_ok=True)

    transport = httpx.HTTPTransport(retries=3)
    with httpx.Client(transport=transport, timeout=60) as client, ThreadPoolExecutor(16) as pool:
        list(pool.map(lambda row: save(client, row), rows))

    (DATASET / "data.yaml").write_text(
        f"path: {DATASET.as_posix()}\ntrain: images/train\nval: images/val\nnames:\n  0: carton\n",
        encoding="utf-8",
    )
    print(f"{len(rows)} images are ready in {DATASET}")


if __name__ == "__main__":
    main()

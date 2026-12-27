from collections.abc import Iterator
from dataclasses import dataclass

from ultralytics import YOLO


@dataclass
class TrackedObject:
    track_id: int
    class_name: str
    confidence: float
    center: tuple[float, float]  # fractions of the frame


def track(
    source: str, weights: str, classes: list[str], confidence: float
) -> Iterator[list[TrackedObject]]:
    """Run YOLO + ByteTrack over a video or stream and yield the objects in each frame."""
    model = YOLO(weights)
    names = model.names
    class_ids = [class_id for class_id, name in names.items() if name in classes]
    if len(class_ids) != len(classes):
        raise ValueError(f"{classes} not all found in the model, which has {list(names.values())}")

    results = model.track(
        source=source,
        stream=True,
        tracker="bytetrack.yaml",
        classes=class_ids,
        conf=confidence,
        verbose=False,
    )
    for result in results:
        boxes = result.boxes
        if boxes.id is None:  # nothing tracked in this frame
            yield []
            continue
        yield [
            TrackedObject(int(track_id), names[int(class_id)], float(score), (x, y))
            for track_id, class_id, score, (x, y, _, _) in zip(
                boxes.id, boxes.cls, boxes.conf, boxes.xywhn.tolist(), strict=True
            )
        ]

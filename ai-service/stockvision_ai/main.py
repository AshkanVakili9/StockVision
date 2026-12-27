import logging
import os

from stockvision_ai.backend_client import BackendClient
from stockvision_ai.config import ROOT, Settings
from stockvision_ai.line_counter import LineCounter
from stockvision_ai.tracker import track

log = logging.getLogger("stockvision_ai")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    os.chdir(ROOT)  # so relative paths in .env work from anywhere
    settings = Settings()
    x1, y1, x2, y2 = settings.line
    counter = LineCounter((x1, y1), (x2, y2), reverse=settings.reverse_direction)
    client = BackendClient(settings.backend_url, settings.service_key, settings.camera_id)
    totals = {"INBOUND": 0, "OUTBOUND": 0}

    try:
        for objects in track(
            settings.source, settings.weights, settings.classes, settings.confidence
        ):
            by_id = {obj.track_id: obj for obj in objects}
            for track_id, event_type in counter.update(
                {track_id: obj.center for track_id, obj in by_id.items()}
            ):
                obj = by_id[track_id]
                totals[event_type] += 1
                log.info("%s %s #%s  totals: %s", event_type, obj.class_name, track_id, totals)
                client.send(event_type, obj.class_name, obj.confidence)
    except KeyboardInterrupt:
        log.info("Stopping")
    finally:
        client.close()


if __name__ == "__main__":
    main()

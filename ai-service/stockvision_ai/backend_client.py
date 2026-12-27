import logging
import queue
import threading
import time
import uuid
from datetime import UTC, datetime

import httpx

log = logging.getLogger(__name__)


class BackendClient:
    """Sends events from a background thread, so a slow network never stalls the video.

    Failed sends are retried with the same event_id, which the backend counts only once.
    Unsent events live in memory: they are lost if this process is killed.
    """

    def __init__(self, base_url: str, service_key: str, camera_id: int, *, max_delay=30):
        self.camera_id = camera_id
        self.max_delay = max_delay
        self._http = httpx.Client(
            base_url=base_url, headers={"X-Service-Key": service_key}, timeout=10
        )
        self._queue: queue.Queue[dict | None] = queue.Queue()
        self._thread = threading.Thread(target=self._run)
        self._thread.start()

    def send(self, event_type: str, object_type: str, confidence: float):
        self._queue.put(
            {
                "event_id": str(uuid.uuid4()),
                "camera_id": self.camera_id,
                "event_type": event_type,
                "object_type": object_type,
                "quantity": 1,
                "confidence": round(confidence, 4),
                "timestamp": datetime.now(UTC).isoformat(),
            }
        )

    def close(self):
        """Wait until everything queued has been sent."""
        self._queue.put(None)
        self._thread.join()
        self._http.close()

    def _run(self):
        while (event := self._queue.get()) is not None:
            self._deliver(event)

    def _deliver(self, event: dict):
        delay = 1
        while True:
            try:
                response = self._http.post("/api/events/ingest/", json=event)
                if response.is_success:
                    return
                if response.status_code < 500:
                    # Wrong key or camera id: retrying the same request cannot help.
                    log.error("Event rejected (%s): %s", response.status_code, response.text)
                    return
                problem = f"HTTP {response.status_code}"
            except httpx.TransportError as error:
                problem = repr(error)
            log.warning("Backend unavailable (%s), retrying in %ss", problem, delay)
            time.sleep(delay)
            delay = min(delay * 2, self.max_delay)

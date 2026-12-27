import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from stockvision_ai import backend_client


@pytest.fixture
def server():
    """A fake backend that answers with the queued status codes, then 201."""

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.server.received.append(body)
            self.send_response(self.server.statuses.pop(0) if self.server.statuses else 201)
            self.end_headers()

        def log_message(self, *args):
            pass

    http = HTTPServer(("127.0.0.1", 0), Handler)
    http.received, http.statuses = [], []
    threading.Thread(target=http.serve_forever, daemon=True).start()
    yield http
    http.shutdown()


def send_one(server, monkeypatch):
    monkeypatch.setattr(backend_client.time, "sleep", lambda seconds: None)
    client = backend_client.BackendClient(f"http://127.0.0.1:{server.server_port}", "key", 1)
    client.send("INBOUND", "carton", 0.9)
    client.close()
    return [event["event_id"] for event in server.received]


def test_server_errors_are_retried_with_the_same_id(server, monkeypatch):
    server.statuses = [500, 502]
    ids = send_one(server, monkeypatch)
    assert len(ids) == 3
    assert len(set(ids)) == 1


def test_rejected_events_are_not_retried(server, monkeypatch):
    server.statuses = [400]
    assert len(send_one(server, monkeypatch)) == 1

# arcade_api.py
import json
import os
import threading
import time
import urllib.error
import urllib.request


class ArcadeApiClient:
    def __init__(self):
        self.base_url = os.environ.get(
            "GPI_LAUNCHER_ARCADE_API_URL", "http://127.0.0.1:5055/api/v1"
        ).rstrip("/")
        self.enabled = os.environ.get("GPI_LAUNCHER_CREDIT_MODE", "").lower() == "arcade"

        self._continue_granted = threading.Event()
        self._continue_rejected = threading.Event()
        self._stop = threading.Event()

        if self.enabled:
            self._thread = threading.Thread(target=self._listen_for_events, daemon=True)
            self._thread.start()

    def stop(self):
        self._stop.set()

    def get_credits(self):
        if not self.enabled:
            return 1
        try:
            with urllib.request.urlopen(f"{self.base_url}/credits", timeout=0.4) as response:
                payload = json.loads(response.read().decode("utf-8"))
                return int(payload.get("credits", 0))
        except (OSError, ValueError, urllib.error.URLError):
            return 0

    def spend_credit(self, amount=1):
        if not self.enabled:
            return True
        payload = self._post("/credits/spend", {"amount": amount})
        return bool(payload and payload.get("ok"))

    def request_continue(self, max_credits=0):
        """Prosi launcher o ekran wrzucenia monety (max_credits=0 -> wymagaj monety)."""
        if not self.enabled:
            self._continue_granted.set()
            return True
        self._continue_granted.clear()
        self._continue_rejected.clear()
        payload = self._post("/continue/request", {"maxCredits": max_credits})
        return bool(payload and payload.get("ok"))

    def consume_continue_granted(self):
        if self._continue_granted.is_set():
            self._continue_granted.clear()
            return True
        return False

    def consume_continue_rejected(self):
        if self._continue_rejected.is_set():
            self._continue_rejected.clear()
            return True
        return False

    def _post(self, path, payload):
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=0.5) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            try:
                return json.loads(error.read().decode("utf-8"))
            except (OSError, ValueError):
                return None
        except (OSError, ValueError, urllib.error.URLError):
            return None

    def _listen_for_events(self):
        while not self._stop.is_set():
            try:
                request = urllib.request.Request(
                    f"{self.base_url}/events",
                    headers={"Accept": "text/event-stream"},
                )
                with urllib.request.urlopen(request, timeout=10) as response:
                    event_name = "message"
                    data_lines = []
                    for raw_line in response:
                        if self._stop.is_set():
                            return
                        line = raw_line.decode("utf-8").strip()
                        if not line:
                            self._handle_event(event_name, "\n".join(data_lines))
                            event_name = "message"
                            data_lines = []
                            continue
                        if line.startswith("event:"):
                            event_name = line[6:].strip()
                        elif line.startswith("data:"):
                            data_lines.append(line[5:].strip())
            except (OSError, urllib.error.URLError):
                if not self._stop.is_set():
                    time.sleep(1)

    def _handle_event(self, event_name, data):
        if event_name == "continueAccepted":
            self._continue_granted.set()
        elif event_name == "continueRejected":
            self._continue_rejected.set()

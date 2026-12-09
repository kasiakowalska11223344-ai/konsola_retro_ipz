"""One-credit sessions for GamingPiLauncher; no external dependencies."""

import json
import os
import urllib.error
import urllib.request


class CreditApiError(RuntimeError):
    """The launcher did not provide a definitive credit-spend result."""


class ArcadeApiClient:
    def __init__(self):
        self.base_url = os.environ.get(
            "GPI_LAUNCHER_ARCADE_API_URL", "http://127.0.0.1:5055/api/v1"
        ).rstrip("/")
        self.enabled = os.environ.get(
            "GPI_LAUNCHER_CREDIT_MODE", ""
        ).lower() == "arcade"
        self._attempted = False
        self._authorized = False

    def start_session(self):
        """Spend exactly one credit before allowing the single round.

        A repeated call never issues a second POST, even after a timeout.
        Desktop sessions do not contact the launcher.
        """
        if self._attempted:
            return self._authorized
        self._attempted = True
        if not self.enabled:
            self._authorized = True
            return True

        request = urllib.request.Request(
            f"{self.base_url}/credits/spend",
            data=json.dumps({"amount": 1}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            try:
                with urllib.request.urlopen(request, timeout=0.5) as response:
                    payload = json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as error:
                # The launcher may report an explicit rejection in an HTTP error.
                with error:
                    payload = json.loads(error.read().decode("utf-8"))
                if isinstance(payload, dict) and payload.get("ok") is False:
                    return False
                raise CreditApiError("Unexpected HTTP response from launcher")
        except (OSError, ValueError) as error:
            # Never retry automatically: the server might already have charged us.
            raise CreditApiError("Could not verify credit payment") from error

        if not isinstance(payload, dict) or type(payload.get("ok")) is not bool:
            raise CreditApiError("Invalid credit response from launcher")
        self._authorized = payload["ok"]
        return self._authorized

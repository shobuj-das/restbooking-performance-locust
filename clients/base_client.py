"""Small Locust HTTP wrapper with response checks and stable metric names."""

from collections.abc import Callable
from typing import Any


class BaseClient:
    def __init__(self, client):
        self.client = client

    def request(
        self,
        method: str,
        path: str,
        *,
        name: str,
        status: int = 200,
        validate: Callable[[Any], bool] | None = None,
        parse_json: bool = True,
        **kwargs,
    ) -> Any | None:
        # Relative paths honor both the configured host and Locust's --host override.
        with self.client.request(
            method, path, name=name, catch_response=True, timeout=10, **kwargs
        ) as response:
            if response.status_code != status:
                response.failure(f"Expected HTTP {status}, got {response.status_code}")
                return None
            if not parse_json:
                response.success()
                return True
            try:
                payload = response.json()
            except ValueError:
                response.failure("Response is not valid JSON")
                return None
            if validate is not None and not validate(payload):
                response.failure("Response JSON has an unexpected shape")
                return None
            response.success()
            return payload

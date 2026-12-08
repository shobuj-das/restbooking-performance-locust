"""Token authentication for write scenarios."""

from clients.base_client import BaseClient
from config.endpoints import EndPoint


class AuthClient(BaseClient):
    def create_token(self, username, password):
        data = self.request(
            "POST", EndPoint.AUTH, name="POST /auth",
            json={"username": username, "password": password},
            validate=lambda value: isinstance(value, dict)
            and isinstance(value.get("token"), str) and bool(value["token"]),
        )
        return data["token"] if data else None

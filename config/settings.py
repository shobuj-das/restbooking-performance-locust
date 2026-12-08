"""Runtime configuration for load generation."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("BASE_URL", "https://restful-booker.herokuapp.com").rstrip("/")
    write_enabled: bool = os.getenv("WRITE_ENABLED", "false").lower() in {"1", "true", "yes"}
    auth_username: str = os.getenv("AUTH_USERNAME", "")
    auth_password: str = os.getenv("AUTH_PASSWORD", "")


settings = Settings()

if settings.write_enabled and (not settings.auth_username or not settings.auth_password):
    raise ValueError("WRITE_ENABLED requires AUTH_USERNAME and AUTH_PASSWORD")

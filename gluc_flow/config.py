import os
from pathlib import Path


def configure_app(app, instance_path: Path) -> None:
    environment = os.environ.get("GLUCOFLOW_ENV", "development").lower()
    secret = os.environ.get("GLUCOFLOW_SECRET_KEY")
    if environment == "production" and not secret:
        raise RuntimeError("GLUCOFLOW_SECRET_KEY is required in production")

    app.config.from_mapping(
        SECRET_KEY=secret or "dev-only-change-me",
        DATABASE=os.environ.get(
            "GLUCOFLOW_DATABASE", str(instance_path / "glucoflow.sqlite3")
        ),
        SESSION_COOKIE_NAME="glucoflow_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("GLUCOFLOW_SECURE_COOKIE") == "1",
        MAX_CONTENT_LENGTH=1 * 1024 * 1024,
    )


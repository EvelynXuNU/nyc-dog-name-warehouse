"""Connection settings stay local; no credentials belong in source control."""

from __future__ import annotations

import os
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RAW_SCHEMA = "DOG_NAMES_RAW"
ANALYTICS_SCHEMA = "DOG_NAMES"


def identifier(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
        raise ValueError(f"Invalid SQL identifier: {value!r}")
    return value.upper()


def connection_settings() -> dict:
    path = Path(os.getenv("DOG_NAMES_PROFILES_DIR", str(ROOT / ".local"))) / "profiles.yml"
    profile = yaml.safe_load(path.read_text())["nyc_dog_names"]
    cfg = profile["outputs"][profile.get("target", "dev")].copy()
    cfg.pop("type", None)
    cfg.pop("threads", None)
    # Supports key-pair authentication for unattended execution, without secrets in YAML.
    for key in [
        "account",
        "user",
        "warehouse",
        "database",
        "role",
        "authenticator",
        "private_key_file",
        "password",
        "token",
    ]:
        if value := os.getenv(f"SNOWFLAKE_{key.upper()}"):
            cfg[key] = value
    cfg.update(login_timeout=180, network_timeout=60, external_browser_timeout=600)
    return cfg


def connect():
    import snowflake.connector

    return snowflake.connector.connect(**connection_settings())

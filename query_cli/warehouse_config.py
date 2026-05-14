from __future__ import annotations

import os
from pathlib import Path
from typing import Any


WAREHOUSE_DEFAULTS = {
    "STARROCKS_HOST": "101.126.26.162",
    "STARROCKS_PORT": "9030",
    "STARROCKS_DATABASE": "hive.aws",
    "SPARKSQL_HOST": "101.126.34.246",
    "SPARKSQL_PORT": "10010",
}


def default_config_dir() -> Path:
    override = os.environ.get("BI_QUERY_CONFIG_DIR")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".config" / "c-query-cli"


def default_warehouse_env_path() -> Path:
    override = os.environ.get("BI_QUERY_WAREHOUSE_ENV")
    if override:
        return Path(override).expanduser()
    return default_config_dir() / "warehouse.env"


def load_env(env_path: str | Path) -> dict[str, str]:
    path = Path(env_path).expanduser()
    if not path.exists():
        raise FileNotFoundError(f"warehouse env 不存在：{path}")
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip("'\"")
    return values


def write_env(env_path: str | Path, values: dict[str, str]) -> Path:
    path = Path(env_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    merged = {**WAREHOUSE_DEFAULTS, **values}
    keys = (
        "STARROCKS_HOST",
        "STARROCKS_PORT",
        "STARROCKS_USER",
        "STARROCKS_PASSWORD",
        "STARROCKS_DATABASE",
        "SPARKSQL_HOST",
        "SPARKSQL_PORT",
        "SPARKSQL_USERNAME",
        "SPARKSQL_PASSWORD",
    )
    body = "\n".join(f"{key}={merged.get(key, '')}" for key in keys) + "\n"
    path.write_text(body, encoding="utf-8")
    path.chmod(0o600)
    return path


def build_query_config(env: dict[str, str]) -> dict[str, Any]:
    merged = {**WAREHOUSE_DEFAULTS, **env}
    return {
        "starrocks": {
            "host": merged["STARROCKS_HOST"],
            "port": int(merged["STARROCKS_PORT"]),
            "user": merged["STARROCKS_USER"],
            "password": merged["STARROCKS_PASSWORD"],
            "database": merged.get("STARROCKS_DATABASE", "hive.aws"),
        },
        "sparksql": {
            "db_host": merged["SPARKSQL_HOST"],
            "db_port": int(merged["SPARKSQL_PORT"]),
            "username": merged["SPARKSQL_USERNAME"],
            "password": merged["SPARKSQL_PASSWORD"],
        },
    }

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


DEFAULT_CONFIG_PATH = Path(__file__).with_name("config.json")


def resolve_config_path(config_path: str | Path | None = None) -> Path:
    if config_path:
        return Path(config_path).expanduser()
    env_path = os.environ.get("BIZ_QUERY_CONFIG")
    if env_path:
        return Path(env_path).expanduser()
    return DEFAULT_CONFIG_PATH


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    path = resolve_config_path(config_path)
    if not path.exists():
        raise FileNotFoundError(
            f"配置文件不存在：{path}。请复制 config.template.json 为 config.json，并填入本地账号密码。"
        )
    with path.open(encoding="utf-8") as f:
        config = json.load(f)
    if "starrocks" not in config or "sparksql" not in config:
        raise ValueError("配置文件必须包含 starrocks 和 sparksql 两段配置")
    return config

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path


def create_run_artifacts(
    sql: str,
    query: str | None = None,
    output_dir: str | Path | None = None,
    execute: bool = False,
) -> dict[str, str]:
    directory = Path(output_dir).expanduser() if output_dir else _default_output_dir(query)
    directory.mkdir(parents=True, exist_ok=True)
    sql_file = directory / "query.sql"
    result_file = directory / "result.csv"
    metadata_file = directory / "metadata.json"

    sql_file.write_text(sql.strip().rstrip(";") + ";\n", encoding="utf-8")
    metadata = {
        "query": query,
        "execute": execute,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "output_dir": str(directory),
        "sql_file": str(sql_file),
        "result_file": str(result_file),
        "metadata_file": str(metadata_file),
    }
    metadata_file.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "output_dir": str(directory),
        "sql_file": str(sql_file),
        "result_file": str(result_file),
        "metadata_file": str(metadata_file),
    }


def _default_output_dir(query: str | None) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return Path.cwd() / "c-query-cli-runs" / f"{timestamp}-{_slug(query or 'sql')}"


def _slug(text: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9]+|[\u4e00-\u9fff]+", text.lower())
    value = "-".join(tokens)[:48].strip("-")
    return value or "sql"

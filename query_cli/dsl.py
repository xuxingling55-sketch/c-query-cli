from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class QueryDSL:
    question: str
    scenario: str
    start_day: str
    end_day: str
    granularity: str
    intent_confidence: str

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["time_range"] = {
            "start_day": self.start_day,
            "end_day": self.end_day,
        }
        del data["start_day"]
        del data["end_day"]
        return data

    def to_sql_params(self, limit: str = "10000") -> dict[str, str]:
        return {
            "start_day": self.start_day,
            "end_day": self.end_day,
            "limit": limit,
        }

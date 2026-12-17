from dataclasses import dataclass, field
from hashlib import sha256
from typing import Any

TYPES = ("domain", "ipv4", "ipv6", "ipv4-cidr", "ipv6-cidr", "url")
CATEGORIES = {
    "PH": "phishing",
    "BP": "financial-phishing",
    "MD": "malware",
    "MI": "malware",
    "MU": "malware",
    "MC": "c2",
    "CA": "cyber-attack",
}


def category(code: str) -> str:
    return CATEGORIES.get(code) or "other-" + sha256(code.encode()).hexdigest()[:16]


class Failure(Exception):
    def __init__(self, kind: str, message: str):
        self.kind = kind
        super().__init__(message)


def require(ok: Any, message: str, kind: str = "validation") -> None:
    if not ok:
        raise Failure(kind, message)


@dataclass(slots=True)
class IOC:
    indicator: str
    indicator_type: str
    source: str
    source_record_id: str
    category: str
    retrieved_at: str
    published_at: str | None = None
    criticality_level: int | None = None
    connection_type: str | None = None
    confidence: int | None = None
    first_seen: str | None = None
    last_seen: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)

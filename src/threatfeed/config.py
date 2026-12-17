import math
import re
import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any

from .models import CATEGORIES, TYPES, Failure, require

SGB = "https://siberguvenlik.gov.tr/api/address/index"
LITE_DAYS = {f"lite-{days}d": days for days in (90, 180, 365)}
PROFILES = {*LITE_DAYS, "full", "critical", "high-confidence", "custom", *CATEGORIES.values()}


@dataclass
class Source:
    adapter: str
    endpoint: str
    terms: str
    enabled: bool = False
    redistribution: bool = False
    types: list[str] = field(default_factory=lambda: list(TYPES))
    min_records: int = 1
    max_records: int = 2000000
    page_size: int = 5000
    max_response: int = 8388608
    timeout: int = 30
    retries: int = 3
    delay: float = 1.0
    backoff: float = 2.0
    interval_minutes: int = 55
    date_filter: bool = False
    default_confidence: int | None = None
    api_key_env: str = ""


@dataclass
class Vendor:
    profiles: list[str]
    records: int = 50000
    bytes: int = 8000000
    shards: int = 64
    critical: int = 9
    confidence: int = 90
    categories: list[str] = field(default_factory=list)


@dataclass
class Settings:
    sources: dict[str, Source]
    vendors: dict[str, Vendor] = field(default_factory=dict)
    project: str = "ThreatFeed Hub"
    output: str = "var"
    state: str = "inventory"
    branch: str = "feeds"
    level: str = "INFO"
    full_hours: int = 24
    overlap_hours: int = 6
    max_records: int = 2000000
    max_bytes: int = 90000000
    min_valid: int = 1
    max_drop: float = 0.25
    max_growth: float = 0.5
    max_invalid: float = 0.02
    special_ips: bool = False
    include_url_hosts: bool = False
    allowlist: bool = True
    denylist: bool = True
    min_prefix4: int = 16
    min_prefix6: int = 32
    dashboard: bool = True
    stale_hours: int = 3
    webhook_host: str = ""
    folder: Path = field(default=Path("config"), init=False)


def check_types(obj: Any) -> None:
    for f in fields(obj):
        value = getattr(obj, f.name)
        if f.type in (str, int, bool, float):
            require(
                type(value) is f.type or (f.type is float and type(value) is int),
                f"Geçersiz {f.name}",
                "configuration",
            )
            if f.type in (int, float):
                require(math.isfinite(value) and value >= 0, f"Geçersiz {f.name}", "configuration")
        if f.type == list[str]:
            require(
                isinstance(value, list)
                and all(type(v) is str and v for v in value)
                and len(value) == len(set(value)),
                f"Geçersiz {f.name}",
                "configuration",
            )


def load(path: Path) -> Settings:
    from .exporters import PRODUCTS

    try:
        data = tomllib.loads(path.read_text("utf8"))
        cfg = Settings(
            **{
                **data,
                "sources": {k: Source(**v) for k, v in data["sources"].items()},
                "vendors": {k: Vendor(**v) for k, v in data.get("vendors", {}).items()},
            }
        )
        cfg.folder = path.resolve().parent
        check_types(cfg)

        def valid(ok: Any, label: str) -> None:
            require(ok, f"Geçersiz {label}", "configuration")

        valid(cfg.level in {"DEBUG", "INFO", "WARNING", "ERROR"}, "log level")
        valid(
            cfg.project
            and len(cfg.project) <= 100
            and cfg.output
            and ".." not in Path(cfg.output).parts
            and Path(cfg.output).name not in ("", ".git"),
            "output/project",
        )
        for name in [cfg.state, cfg.branch, *cfg.sources]:
            valid(re.fullmatch("[a-z][a-z0-9_-]{0,47}", name), "name")
        valid(
            cfg.branch not in {"main", "master"}
            and cfg.state not in {"feeds", "metadata", "web"}
            and "denylist" not in cfg.sources,
            "reserved name",
        )
        valid(
            0 < cfg.min_valid <= cfg.max_records
            and cfg.max_bytes > 0
            and 0 <= cfg.max_drop < 1
            and cfg.max_invalid < 1
            and cfg.full_hours
            and cfg.stale_hours
            and 1 <= cfg.min_prefix4 <= 32
            and 1 <= cfg.min_prefix6 <= 128,
            "limits",
        )
        valid(
            not cfg.webhook_host or re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", cfg.webhook_host),
            "webhook host",
        )
        for s in cfg.sources.values():
            check_types(s)
            valid(
                s.terms
                and s.types
                and set(s.types) <= set(TYPES)
                and 0 < s.min_records <= s.max_records
                and 1 <= s.page_size <= 9999
                and s.max_response
                and 1 <= s.timeout <= 120
                and s.retries <= 6
                and 0.5 <= s.delay <= 60
                and 1 <= s.backoff <= 60,
                "source limits",
            )
            valid(
                s.default_confidence is None
                or (type(s.default_confidence) is int and 0 <= s.default_confidence <= 100),
                "confidence",
            )
            valid(not s.api_key_env, "key for unauthenticated adapter")
            valid(
                (s.adapter == "sgb" and s.endpoint == SGB)
                or (s.adapter == "file" and re.fullmatch(r"[A-Za-z0-9_-]+\.txt", s.endpoint)),
                "source endpoint",
            )
        for key, v in cfg.vendors.items():
            check_types(v)
            valid(
                key in PRODUCTS
                and v.profiles
                and set(v.profiles) <= PROFILES
                and ("custom" not in v.profiles or v.categories)
                and 0 < v.records <= cfg.max_records
                and 0 < v.bytes <= cfg.max_bytes
                and 0 < v.shards <= 1000
                and 1 <= v.critical <= 10
                and v.confidence <= 100,
                "vendor",
            )
        return cfg
    except (TypeError, KeyError, AttributeError, ValueError, OSError, OverflowError) as exc:
        raise Failure(
            "configuration", "Ayarlar yüklenemedi. TOML anahtar ve türlerini kontrol edin."
        ) from exc

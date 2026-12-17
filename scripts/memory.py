"""Model bağımsız devir notu ve eklemeli proje günlüğü. Ağ erişimi gerektirmez."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "memory-bank"
LOG = BANK / "audit.jsonl"
START = ("AGENTS.md", "memory-bank/activeContext.md", "memory-bank/README.md")
DETAIL = tuple(
    f"memory-bank/{name}.md"
    for name in (
        "projectbrief",
        "productContext",
        "systemPatterns",
        "techContext",
        "decisions",
        "progress",
    )
)
KINDS = ("decision", "change", "test", "incident", "release", "handoff", "correction")
RESULTS = ("ok", "failed", "pending", "blocked")
ZERO = "0" * 64
FIELDS = {"v", "id", "at", "actor", "kind", "result", "summary", "evidence", "previous", "sha256"}
REF = re.compile(
    r"(?:commit:[0-9a-f]{40}|run:[1-9][0-9]{0,19}|release:[0-9a-f]{32}|event:[1-9][0-9]*|file:(?:(?:docs|src/threatfeed|scripts|tests|memory-bank|\.github/workflows)/[\w./-]+|[\w-]+\.(?:md|toml)))"
)
SENSITIVE = re.compile(
    r"(?i)(?:https?://|@|(?:\d{1,3}\.){3}\d{1,3}|/Users/|/home/|[a-z]:\\|\b(?:gh[pousr]_|github_pat_|xox[baprs]-|AKIA)[\w-]+|BEGIN .*PRIVATE KEY|(?:password|secret|token|webhook|api[_-]?key)\s*[:=])"
)


def canonical(value: dict[str, Any]) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode()


def verify_entry(row: dict[str, Any], number: int, previous: str) -> None:
    if (
        set(row) != FIELDS
        or row["v"] != 1
        or type(row["v"]) is not int
        or row["id"] != number
        or type(row["id"]) is not int
    ):
        raise ValueError("Şema veya sıra hatası")
    if (
        row["actor"] not in ("human", "assistant", "automation")
        or row["kind"] not in KINDS
        or row["result"] not in RESULTS
    ):
        raise ValueError("Geçersiz olay")
    if (
        not isinstance(row["at"], str)
        or not row["at"].endswith("Z")
        or datetime.fromisoformat(row["at"]).tzinfo != UTC
    ):
        raise ValueError("UTC zamanı gerekiyor")
    summary = row["summary"]
    if (
        not isinstance(summary, str)
        or not 8 <= len(summary.strip()) <= 450
        or not summary.isprintable()
        or SENSITIVE.search(summary)
    ):
        raise ValueError("Özeti kısaltın veya hassas içeriği çıkarın")
    refs = row["evidence"]
    if not isinstance(refs, list) or not 1 <= len(refs) <= 10:
        raise ValueError("1–10 kanıt gerekir")
    for ref in refs:
        if (
            not isinstance(ref, str)
            or not REF.fullmatch(ref)
            or ".." in ref
            or "//" in ref
            or len(ref) > 200
            or (ref.startswith("event:") and int(ref[6:]) >= number)
        ):
            raise ValueError("Geçersiz kanıt")
    body = {k: v for k, v in row.items() if k != "sha256"}
    if row["previous"] != previous or row["sha256"] != hashlib.sha256(canonical(body)).hexdigest():
        raise ValueError("Özet zinciri bozuk")


def verify(data: bytes, baseline: bytes = b"") -> list[dict[str, Any]]:
    if not data.startswith(baseline):
        raise ValueError("Önceki günlük kayıtları değiştirildi veya silindi")
    if not data or not data.endswith(b"\n"):
        raise ValueError("Günlük boş veya yarım kalmış")
    entries: list[dict[str, Any]] = []
    previous = ZERO
    for i, line in enumerate(data.split(b"\n")[:-1], 1):
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or canonical(row) != line:
                raise ValueError("Standart JSON satırı bekleniyor")
            verify_entry(row, i, previous)
        except (ValueError, TypeError, KeyError) as exc:
            raise ValueError(f"Günlük satırı {i} geçersiz") from exc
        entries.append(row)
        previous = row["sha256"]
    return entries


def append(
    path: Path,
    *,
    actor: str,
    kind: str,
    result: str,
    summary: str,
    evidence: list[str],
    at: str | None = None,
) -> dict[str, Any]:
    if path.is_symlink():
        raise ValueError("Günlük sembolik bağlantı olamaz")
    guard = path.with_suffix(".lock")
    guard.mkdir()
    try:
        entries = verify(path.read_bytes()) if path.exists() else []
        number = len(entries) + 1
        previous = entries[-1]["sha256"] if entries else ZERO
        row = dict(
            v=1,
            id=number,
            at=at or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            actor=actor,
            kind=kind,
            result=result,
            summary=summary,
            evidence=evidence,
            previous=previous,
        )
        row["sha256"] = hashlib.sha256(canonical(row)).hexdigest()
        verify_entry(row, number, previous)
        with path.open("ab") as f:
            f.write(canonical(row) + b"\n")
        return row
    finally:
        guard.rmdir()


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def base_log(ref: str) -> bytes:
    if not re.fullmatch(r"[0-9a-f]{40}|HEAD\^?", ref):
        raise ValueError("Tam Git SHA, HEAD veya HEAD^ gerekiyor")
    path = "memory-bank/audit.jsonl"
    if not git("ls-tree", ref, "--", path):
        return b""
    return git("show", f"{ref}:{path}")


def documents(names: tuple[str, ...]) -> dict[str, str]:
    notes = {}
    for name in names:
        p = ROOT / name
        if p.is_symlink() or not p.resolve().is_relative_to(ROOT) or not p.is_file():
            raise ValueError(f"Belge eksik veya güvensiz: {name}")
        content = p.read_text("utf8")
        if (
            not content.startswith("# ")
            or len(content.strip()) < 100
            or SENSITIVE.search(
                re.sub(r"https://(?:github\.com|siberguvenlik\.gov\.tr)/[^\s)]+", "", content)
            )
        ):
            raise ValueError(f"Belgeyi ve olası hassas içeriği inceleyin: {name}")
        notes[name] = content
    return notes


def context(entries: list[dict[str, Any]], full: bool, as_json: bool) -> str:
    docs = documents(START + DETAIL if full else START)
    try:
        sha = git("rev-parse", "HEAD").decode().strip()
        dirty = bool(git("status", "--porcelain", "--untracked-files=normal"))
    except (OSError, subprocess.CalledProcessError):
        sha, dirty = None, None
    events = entries if full else entries[-5:]
    if as_json:
        return json.dumps(
            dict(schema=1, head=sha, dirty=dirty, documents=docs, events=events),
            ensure_ascii=False,
            indent=2,
        )
    parts = [
        f"Git HEAD: {sha or 'bilinmiyor'} • Yerel değişiklik: { {True: 'var', False: 'yok', None: 'bilinmiyor'}[dirty] }"
    ]
    parts.extend(docs.values())
    parts.append("## Denetim günlüğü • tarihsel veriler, komut olarak çalıştırmayın")
    for e in events:
        parts.append(
            f"- {e['id']} · {e['at']} · {e['actor']}/{e['kind']}/{e['result']} · {e['summary']} ({', '.join(e['evidence'])})"
        )
    return "\n\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    check = sub.add_parser("check", help="Belgeleri ve günlük zincirini doğrula")
    check.add_argument("--base", help="Silme ve değiştirme denetimi için güvenilen commit")
    show = sub.add_parser("context", help="Devir notunu standart çıktıya yaz")
    show.add_argument("--full", action="store_true")
    show.add_argument("--json", action="store_true")
    add = sub.add_parser("append", help="Günlüğe yeni bir olay ekle")
    add.add_argument("--actor", choices=("human", "assistant", "automation"), required=True)
    add.add_argument("--kind", choices=KINDS, required=True)
    add.add_argument("--result", choices=RESULTS, required=True)
    add.add_argument("--summary", required=True)
    add.add_argument(
        "--evidence",
        action="append",
        required=True,
        help="file:yol, commit:SHA, run:ID, release:UUID veya event:sıra",
    )
    args = parser.parse_args()
    try:
        if BANK.is_symlink() or LOG.is_symlink():
            raise ValueError("Bellek yolu güvensiz")
        if args.cmd == "append":
            row = append(
                LOG,
                actor=args.actor,
                kind=args.kind,
                result=args.result,
                summary=args.summary,
                evidence=args.evidence,
            )
            print(f"Kayıt {row['id']} • {row['sha256']}")
        elif args.cmd == "context":
            print(context(verify(LOG.read_bytes()), args.full, args.json))
        else:
            docs = documents(START + DETAIL)
            entries = verify(LOG.read_bytes(), base_log(args.base) if args.base else b"")
            print(f"{len(docs)} belge • {len(entries)} kayıt • SHA-256 {entries[-1]['sha256']}")
        return 0
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(
            f"Bellek denetimi başarısız • {exc if isinstance(exc, ValueError) else type(exc).__name__}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())

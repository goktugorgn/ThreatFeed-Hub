"""Yalnızca doğrulanmış Pages paketinden alınan sayaçları README'ye taşı."""

import json
import re
import sys
from pathlib import Path

TYPES = ("domain", "ipv4", "url", "ipv6", "ipv4-cidr", "ipv6-cidr")
CATEGORIES = ("financial-phishing", "phishing", "malware", "c2", "cyber-attack")
FIELDS = {"total", *TYPES, *CATEGORIES}
MARKER = re.compile(r"(<!-- tfh:([a-z0-9-]+) -->)[0-9][0-9.]*")


def counts(stats):
    values = {"total": stats["total"]}
    values.update({k: stats["types"].get(k, 0) for k in TYPES})
    values.update({k: stats["categories"].get(k, 0) for k in CATEGORIES})
    validate(values)
    return values


def validate(values):
    if (
        not isinstance(values, dict)
        or values.keys() != FIELDS
        or any(type(v) is not int or not 0 <= v <= 10**12 for v in values.values())
        or not values["total"]
        or sum(values[k] for k in TYPES) != values["total"]
        or any(values[k] > values["total"] for k in CATEGORIES)
    ):
        raise ValueError("Dashboard sayaçları doğrulanamadı")


def render(text, values):
    validate(values)
    keys = [match[1] for match in MARKER.findall(text)]
    if len(keys) != len(FIELDS) or set(keys) != FIELDS:
        raise ValueError("Dashboard işaretleri eksik veya yinelenmiş")
    return MARKER.sub(lambda m: m[1] + f"{values[m[2]]:,}".replace(",", "."), text)


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        data = json.loads(Path("public/metadata/statistics.json").read_bytes())
        print("counts=" + json.dumps(counts(data), separators=(",", ":")))
    elif sys.argv[1:] == ["update"]:
        path = Path("README.md")
        if path.is_symlink():
            raise ValueError("README sembolik bağlantı olamaz")
        before = path.read_bytes().decode("utf8")
        after = render(before, json.load(sys.stdin))
        if after != before:
            path.write_bytes(after.encode("utf8"))
    else:
        raise SystemExit("export veya update gerekiyor")

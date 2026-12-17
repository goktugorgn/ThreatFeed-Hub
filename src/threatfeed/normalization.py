import ipaddress as ip
import re
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import idna

from .config import Settings

NAMES = {
    "domain": "domains",
    "url": "urls",
    "ipv4": "ipv4",
    "ipv6": "ipv6",
    "ipv4-cidr": "ipv4-cidr",
    "ipv6-cidr": "ipv6-cidr",
}


def domain(raw: str) -> str:
    name = raw.removesuffix(".").lower()
    if not name.isascii() or "xn--" in name:
        name = idna.encode(name, uts46=True, std3_rules=True, transitional=False).decode()
    labels = name.split(".")
    if (
        len(name) > 253
        or len(labels) < 2
        or labels[-1].isdigit()
        or any(not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) for label in labels)
    ):
        raise ValueError("Geçersiz DNS adı")
    return name


def address(raw: str, special: bool) -> tuple[str, str]:
    if "%" in raw:
        raise ValueError("Scoped address")
    if "/" in raw:
        net = ip.ip_network(raw, strict=True)
        if not raw.split("/")[1].isdigit():
            raise ValueError("Geçersiz ağ öneki")
        ends = (net.network_address, net.broadcast_address)
        kind = f"ipv{net.version}-cidr"
        value = str(net)
        if not special and any(net.overlaps(n) for n in BLOCKS if net.version == n.version):
            raise ValueError("Special network")
    else:
        a = ip.ip_address(raw)
        ends = (a, a)
        kind = f"ipv{a.version}"
        value = str(a)
    if not special and any(
        not x.is_global
        or x.is_multicast
        or x.is_reserved
        or x.is_loopback
        or x.is_link_local
        or x.is_unspecified
        or getattr(x, "is_site_local", False)
        for x in ends
    ):
        raise ValueError("Non-public address")
    return value, kind


BLOCKS = tuple(
    map(
        ip.ip_network,
        (
            "0.0.0.0/8",
            "10.0.0.0/8",
            "100.64.0.0/10",
            "127.0.0.0/8",
            "169.254.0.0/16",
            "172.16.0.0/12",
            "192.0.0.0/24",
            "192.0.2.0/24",
            "192.88.99.0/24",
            "192.168.0.0/16",
            "198.18.0.0/15",
            "198.51.100.0/24",
            "203.0.113.0/24",
            "224.0.0.0/4",
            "240.0.0.0/4",
            "::/96",
            "::ffff:0:0/96",
            "100::/64",
            "2001:db8::/32",
            "2001::/23",
            "2002::/16",
            "3fff::/20",
            "fc00::/7",
            "fe80::/10",
            "ff00::/8",
        ),
    )
)


class SensitiveURL(ValueError):
    """Reject the whole IOC. Removing parameters could broaden the block."""


def check_parameters(query: str, *, sgb: bool = False) -> None:
    for key, value in parse_qsl(query.replace(";", "&")):
        compact = re.sub(r"[^a-z0-9]", "", key.lower())
        if value and (
            compact.endswith(("apikey", "password", "passwd", "secret"))
            or (not sgb and compact.endswith("token"))
        ):
            raise SensitiveURL("Hassas parametre içeren URL yayımlanamaz")


def normalize(
    text: str, hint: str = "", special: bool = False, *, sgb: bool = False
) -> tuple[str, str, str]:
    raw = text.strip()
    if not raw or len(raw) > 4096 or not raw.isprintable() or re.search(r"\s|[\\<>\"]", raw):
        raise ValueError("Malformed indicator")
    try:
        value, kind = address(raw, special)
        host = ""
    except ValueError:
        if not hint and re.fullmatch(r"[0-9.]+/[0-9]+", raw):
            raise ValueError("Geçersiz CIDR") from None
        if not any(c in raw for c in "/?#") and hint != "url":
            value, kind, host = domain(raw), "domain", ""
        else:
            if re.search(r"%(?![\da-fA-F]{2})", raw) or raw.startswith("//"):
                raise ValueError("Malformed URL") from None
            explicit = bool(re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", raw))
            parts = urlsplit(raw if explicit else "//" + raw)
            check_parameters(parts.query, sgb=sgb)
            check_parameters(parts.fragment.split("?", 1)[-1], sgb=sgb)
            if (
                parts.scheme not in ("", "http", "https")
                or not parts.hostname
                or parts.username is not None
                or parts.netloc.endswith(":")
                or parts.port == 0
            ):
                raise ValueError("Geçersiz URL sunucusu") from None
            if not explicit and not parts.path and not parts.query and not parts.fragment:
                raise ValueError("Missing path") from None
            h = parts.hostname
            try:
                ip.ip_address(h)
            except ValueError:
                host = domain(h)
                authority = host
            else:
                host, _ = address(h, special)
                authority = f"[{host}]" if ":" in host else host
            if parts.port:
                authority += f":{parts.port}"
            if "[" in parts.netloc and not re.fullmatch(r"\[[^\]]+\](:[0-9]+)?", parts.netloc):
                raise ValueError("Bad brackets") from None
            prefix = parts.scheme + "://" if explicit else ""
            value = prefix + authority + raw[len(prefix) + len(parts.netloc) :]
            kind = "url"
    if hint and hint != kind:
        raise ValueError("Indicator type mismatch")
    return value, kind, host


def entries(folder: Path, group: str, special: bool) -> Iterator[tuple[str, str, str, bool]]:
    for name, hint in [
        ("domains", "domain"),
        ("ipv4", "ipv4"),
        ("ipv6", "ipv6"),
        ("networks", ""),
        ("urls", "url"),
    ]:
        path = folder / group / (name + ".txt")
        if path.parent.is_symlink() or path.is_symlink():
            raise ValueError("Policy symlink")
        if not path.exists():
            continue
        for line in path.read_text("utf8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            wild = group == "allowlist" and hint == "domain" and line.startswith("*.")
            value, kind, host = normalize(line[2:] if wild else line, hint, special)
            if not hint and not kind.endswith("-cidr"):
                raise ValueError("Expected CIDR")
            yield value, kind, host, wild


class Rules:
    def __init__(self, cfg: Settings):
        self.exact: set[str] = set()
        self.suffix: set[str] = set()
        self.networks: list[ip.IPv4Network | ip.IPv6Network] = []
        if not cfg.allowlist:
            return
        for value, kind, _, wild in entries(cfg.folder, "allowlist", True):
            if wild:
                if len(value.split(".")) < 3 and (
                    len(value.split(".")[0]) <= 3
                    or value in {"github.io", "appspot.com", "blogspot.com"}
                ):
                    raise ValueError("Overbroad wildcard")
                self.suffix.add(value)
            elif kind.endswith("-cidr") or kind in {"ipv4", "ipv6"}:
                net = ip.ip_network(value)
                if net.prefixlen < (cfg.min_prefix4 if net.version == 4 else cfg.min_prefix6):
                    raise ValueError("Overbroad network")
                self.networks.append(net)
                self.exact.add(value)
            else:
                self.exact.add(value)

    def match(self, value: str, kind: str, host: str) -> str:
        key = host or value
        if key in self.exact or value in self.exact:
            return key if key in self.exact else value
        if self.suffix:
            parts = key.split(".")
            for i in range(1, len(parts) - 1):
                if (suffix := ".".join(parts[i:])) in self.suffix:
                    return "*." + suffix
        if self.networks and (kind.startswith("ipv") or host):
            try:
                net = ip.ip_network(key)
            except ValueError:
                return ""
            for rule in self.networks:
                if rule.version == net.version and rule.overlaps(net):
                    return str(rule)
        return ""

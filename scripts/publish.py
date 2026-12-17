"""Use a private index and a fast-forward commit. Never check out feed code."""

import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from threatfeed.cli import LogFormat
from threatfeed.config import Settings, load
from threatfeed.models import Failure, require
from threatfeed.notifications import notify
from threatfeed.publishing import PANEL_ASSETS, current, validate
from threatfeed.scanning import scan
from threatfeed.sync import choose, sync


def git(*args: str, index: Path | None = None, tree: Path | None = None) -> str:
    env = os.environ.copy()
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    if tree:
        env["GIT_WORK_TREE"] = str(tree.resolve())
    return subprocess.run(
        ["git", *args], env=env, check=True, capture_output=True, text=True
    ).stdout.strip()


def remote(ref: str) -> str:
    result = git("ls-remote", "--refs", "origin", ref)
    return result.split()[0] if result else ""


def restore(parent: str, base: Path, index: Path, cfg: Settings) -> Path:
    require(bool(re.fullmatch("[0-9a-f]{40}", parent)), "Tam Git kimliği gerekiyor")
    listing = git("ls-tree", "-r", parent)
    require(
        all(
            re.fullmatch(r"100644 blob [0-9a-f]{40}\t[a-zA-Z0-9_./-]+", line)
            and not any(p.startswith(".") for p in line.split("\t")[1].split("/"))
            for line in listing.splitlines()
        ),
        "Güvensiz yayın ağacı",
    )
    require("\tseal.json" in listing, "Yönetilmeyen dalın üzerine yazılamaz.")
    root = base / "releases" / ("0" * 32)
    root.mkdir(parents=True)
    git("read-tree", parent, index=index)
    git("checkout-index", "--all", "--prefix=" + str(root.resolve()) + "/", index=index)
    # Only managed trees can be imported. The engine can rebuild corrupt state
    # from a full scan, but Pages and rollback always need a validated release.
    require(
        (root / "metadata/manifest.json").is_file() and (root / "feeds/all.txt").is_file(),
        "Yönetilmeyen yayın dalı",
    )
    if os.getenv("ROLLBACK") or "PAGES_DIR" in os.environ:
        validate(root, cfg, False)
    (base / "current").symlink_to(root.resolve(), target_is_directory=True)
    return root


def commit(root: Path, index: Path, parent: str, title: str) -> str:
    git("read-tree", "--empty", index=index)
    git("add", "-f", "--all", "--", ".", index=index, tree=root)
    tree = git("write-tree", index=index)
    return git(
        "-c",
        "user.name=github-actions[bot]",
        "-c",
        "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit-tree",
        tree,
        *(["-p", parent] if parent else []),
        "-m",
        title,
    )


def push(ref: str, parent: str, sha: str) -> None:
    for attempt in range(3):
        current_sha = remote(ref)
        if current_sha == sha:
            return
        require(current_sha == parent, "Yayın çakışması", "publishing")
        try:
            git("push", "origin", sha + ":" + ref)
            return
        except subprocess.CalledProcessError:
            time.sleep(2**attempt)
    require(remote(ref) == sha, "Git gönderimi başarısız", "publishing")


def summary(report: dict[str, Any], outcome: str) -> None:
    stats = report["statistics"]
    lines = [
        "## ThreatFeed Hub",
        f"**{outcome}** · {report['mode']} · {report['started']} → {report['finished']} · {report['elapsed']}s",
        f"Kalite kontrolleri {report['quality']} · {stats['total']} IOCs · +{stats['added']} / −{stats['removed']} · {stats['modified']} değişiklik",
        "",
        "|Kaynak|Durum|İstek|İndirilen|Geçerli|Geçersiz|Toplam|",
        "|---|---|---|---|---|---|---|",
    ]
    for name, s in report["sources"].items():
        lines.append(
            "|"
            + name
            + "|"
            + "|".join(
                str(s[k]) for k in ("status", "requests", "downloaded", "valid", "invalid", "total")
            )
            + "|"
        )
    lines += ["", "Değişen listeler", *["- " + p for p in report["changed"]], *report["warnings"]]
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")


def scan_candidate(root: Path, cfg: Settings) -> None:
    if os.environ.get("GITHUB_ACTIONS") == "true":
        scan(cfg, root)


def sources_fresh(root: Path, cfg: Settings) -> bool:
    """Use the same clock and source policy as sync, including daily reconciliation."""
    try:
        state = validate(root, cfg, deep=False)
        now = datetime.now(UTC)
        enabled = {name for name, source in cfg.sources.items() if source.enabled}
        return (
            bool(enabled)
            and enabled == state["sources"].keys()
            and all(
                choose("auto", cfg, name, state["sources"][name], now) == "cached"
                for name in enabled
            )
        )
    except (Failure, OSError, ValueError, KeyError, TypeError, AttributeError):
        # Let the standard recovery and quality checks handle incomplete state.
        return False


def mark_published() -> None:
    if output := os.getenv("GITHUB_OUTPUT"):
        with Path(output).open("a", encoding="utf8") as f:
            f.write("published=true\n")


def run(cfg: Settings, base: Path) -> None:
    require(os.getenv("GITHUB_REF_TYPE", "branch") == "branch", "Etiketlerden yayın yapılamaz")
    cfg.output = str(base)
    ref = "refs/heads/" + cfg.branch
    require(cfg.branch != os.environ["DEFAULT_BRANCH"], "Varsayılan dala yayın yapılamaz")
    parent = remote(ref)
    index = base / "index"
    target = os.getenv("ROLLBACK", "")
    if parent:
        git("fetch", "--no-tags", *([] if target else ["--depth=1"]), "origin", ref)
        require(git("rev-parse", "FETCH_HEAD") == parent, "Dal değişti")
        if target:
            require(re.fullmatch("[a-f0-9]{40}", target), "Geçersiz geri alma kimliği")
            git("merge-base", "--is-ancestor", target, parent)
        root = restore(target or parent, base, index, cfg)
    if "PAGES_DIR" in os.environ or target:
        require(parent, "Geçerli bir yayın yok")
        state = validate(root, cfg)
        scan_candidate(root, cfg)
        require(
            all(
                k in cfg.sources and cfg.sources[k].enabled and cfg.sources[k].redistribution
                for k in state["sources"]
            ),
            "Yeniden dağıtım onayı eksik",
            "configuration",
        )
    if "PAGES_DIR" in os.environ:
        require(parent and cfg.dashboard, "Panel kullanılamıyor")
        dest = Path(os.environ["PAGES_DIR"])
        dest.mkdir()
        for name in ("feeds", "metadata"):
            shutil.copytree(root / name, dest / name)
        for asset in PANEL_ASSETS:
            if asset == "icon.png" and not (root / asset).exists():
                continue  # Releases before the branding update used an inline shield.
            shutil.copyfile(root / asset, dest / asset)
        return
    dry = os.getenv("DRY_RUN") == "true"
    if target:
        require(
            parent and not dry and all(s.redistribution for s in cfg.sources.values() if s.enabled),
            "Geri alma için yayın ve veri onayı gerekli",
        )
        sha = commit(root, index, parent, "feeds: restore " + target)
        push(ref, parent, sha)
        mark_published()
        print("Geri yüklendi", target, "as", sha)
        return
    mode = os.getenv("MODE") or "auto"
    require(mode in {"auto", "full", "delta"}, "Geçersiz çalışma yöntemi")
    require(
        dry or all(s.redistribution for s in cfg.sources.values() if s.enabled),
        "Yeniden dağıtım onayı eksik",
        "configuration",
    )
    if (
        parent
        and os.getenv("GITHUB_EVENT_NAME") == "schedule"
        and mode == "auto"
        and not dry
        and sources_fresh(root, cfg)
    ):
        message = (
            "Zamanlayıcı çalıştı. Kaynaklar güncel. API sorgusu, yeni commit ve Pages dağıtımı "
            "gerekmedi. Mevcut yayın: " + parent
        )
        print(message)
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf8") as f:
            f.write(message + "\n")
        return
    report = sync(cfg, mode, dry, approve=os.getenv("APPROVE") == "true")
    if dry:
        summary(report, "Deneme")
        return
    release = current(base)
    require(release, "Yayın adayı bulunamadı")
    scan_candidate(release, cfg)
    stats = report["statistics"]
    title = f"feeds: sync completed | mode={report['mode']} | added={stats['added']} | removed={stats['removed']}"
    sha = commit(release, index, parent, title)
    push(ref, parent, sha)
    mark_published()
    summary(report, "Yayınlandı " + sha)
    if report["mode"] == "full":
        notify(cfg, "full_success")
    if any("güncel değil" in w for w in report["warnings"]):
        notify(cfg, "stale")
    if report["warnings"]:
        notify(cfg, "warnings")


def main() -> int:
    handler = logging.StreamHandler()
    handler.setFormatter(LogFormat(True, "publish"))
    logging.basicConfig(handlers=[handler], level="INFO")
    cfg = load(Path("config/settings.toml"))
    try:
        with tempfile.TemporaryDirectory() as folder:
            run(cfg, Path(folder))
    except (Failure, subprocess.SubprocessError, OSError, ValueError, KeyError) as exc:
        kind = exc.kind if isinstance(exc, Failure) else "publishing"
        print(
            f"::error::{kind} failure", str(exc) if isinstance(exc, Failure) else type(exc).__name__
        )
        if os.getenv("DRY_RUN") != "true":
            notify(cfg, kind + "_failure")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

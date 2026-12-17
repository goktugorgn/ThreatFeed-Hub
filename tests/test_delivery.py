import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from scripts import publish
from threatfeed.cli import main
from threatfeed.models import Failure


def test_git_delivery(cfg, api, tmp_path, monkeypatch):
    local = tmp_path / "code"
    local.mkdir()
    monkeypatch.chdir(local)
    publish.git("init", "-b", "main")
    publish.git("init", "--bare", str(tmp_path / "receiver"))
    publish.git("remote", "add", "origin", str(tmp_path / "receiver"))
    monkeypatch.setenv("DEFAULT_BRANCH", "main")
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(tmp_path / "summary"))
    monkeypatch.setenv("MODE", "full")
    monkeypatch.setenv("DRY_RUN", "false")
    monkeypatch.setenv("ROLLBACK", "")
    cfg.sources["sgb"].redistribution = True

    def run(name):
        folder = tmp_path / name
        folder.mkdir()
        publish.run(cfg, folder)
        return publish.remote("refs/heads/feeds")

    a = run("first")
    assert publish.git("show", a + ":feeds/domains.txt").startswith("h1.")
    api[0]["url"] = "replace.example.org"
    b = run("second")
    assert a != b
    assert "replace.example.org" in publish.git("show", b + ":feeds/domains.txt")
    monkeypatch.setenv("ROLLBACK", a)
    c = run("third")
    assert publish.git("rev-parse", c + "^") == b
    assert publish.git("rev-parse", a + "^{tree}") == publish.git("rev-parse", c + "^{tree}")
    assert not (local / "feeds").exists()
    monkeypatch.setenv("ROLLBACK", "")
    monkeypatch.setenv("PAGES_DIR", str(tmp_path / "public"))
    run("fourth")
    assert (tmp_path / "public/index.html").exists()
    icon = Path(__file__).resolve().parents[1] / "src/media/icon.png"
    assert (tmp_path / "public/icon.png").read_bytes() == icon.read_bytes()
    assert not (tmp_path / "public/inventory").exists()


def test_push_retries():
    with (
        patch.object(publish, "remote", return_value="a"),
        patch.object(publish, "git", side_effect=subprocess.CalledProcessError(1, "git")) as call,
        patch("time.sleep"),
        pytest.raises(Failure),
    ):
        publish.push("refs/heads/feeds", "a", "b")
    assert call.call_count == 3
    with patch.object(publish, "remote", return_value="b"), pytest.raises(Failure):
        publish.push("refs/heads/feeds", "a", "c")


def test_cli(cfg, api, monkeypatch, capsys):
    def invoke(command, code=0):
        monkeypatch.setattr(sys, "argv", ["threatfeed", *command.split(), "--json-log"])
        assert main() == code
        captured = capsys.readouterr()
        return json.loads(captured.out) if code == 0 else captured.err

    with patch("threatfeed.cli.load", return_value=cfg):
        assert invoke("status", 1)
        assert invoke("list-sources")["sgb"]["enabled"]
        assert invoke("check-api")["count"] == 2
        assert invoke("sync --mode full")["publication"] == "local"
        assert invoke("status --healthcheck")["health"] == "healthy"
        assert invoke("stats")["total"] == 4
        assert invoke("list-feeds")["feeds/domains.txt"]["count"] == 4
        assert invoke("validate")["verified"]
        for command, name in [
            ("dashboard build", "index.html"),
            ("export --vendor sophos", "manifest.json"),
            ("export --format json", "all.json"),
            ("export --format csv", "all.csv"),
        ]:
            directory = Path(invoke(command)["directory"])
            assert (directory / name).is_file()
            if command == "dashboard build":
                assert (directory / "icon.png").is_file()
                assert 'href="icon.png"' in (directory / name).read_text("utf8")


def test_worker_stops(cfg, api):
    from threatfeed import worker

    with (
        patch.object(worker, "load", return_value=cfg),
        patch.object(worker.signal, "signal"),
        patch.object(worker.threading, "Event") as event,
    ):
        event.return_value.is_set.side_effect = [False, True]
        worker.main()
        event.return_value.wait.assert_called_once_with(3600)
    assert (Path(cfg.output) / "current/metadata/status.json").is_file()


@pytest.mark.parametrize("exit_code", [0, 1, 2])
def test_publication_requires_clean_scan(monkeypatch, tmp_path, exit_code, cfg):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    with patch("subprocess.run") as call:
        call.return_value.returncode = exit_code
        if exit_code:
            with pytest.raises(Failure, match="gizli bilgi"):
                publish.scan_candidate(tmp_path, cfg)
        else:
            publish.scan_candidate(tmp_path, cfg)
        assert call.call_args.args[0][-1] == str(tmp_path)
        assert "--redact" in call.call_args.args[0]
        assert call.call_args.kwargs["capture_output"]

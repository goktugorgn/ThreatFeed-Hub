import json

import pytest

from scripts import memory


def record(path, **values):
    data = dict(
        actor="assistant",
        kind="test",
        result="ok",
        summary="Yerel sınamalar tamamlandı.",
        evidence=["file:tests/test_memory.py"],
    )
    return memory.append(path, **(data | values))


def test_chain_and_baseline(tmp_path):
    path = tmp_path / "audit.jsonl"
    one = record(path)
    old = path.read_bytes()
    two = record(path, kind="correction", evidence=["event:1"])
    new = path.read_bytes()
    assert memory.verify(new, old) == [one, two]
    assert two["previous"] == one["sha256"]
    for invalid in (
        new[::-1],
        new[:-1],
        new.replace(b"Yerel", b"yerel"),
        old + old,
        new.splitlines(keepends=True)[1],
        b"",
        b"{}\n",
    ):
        with pytest.raises(ValueError):
            memory.verify(invalid)
    with pytest.raises(ValueError):
        memory.verify(old, new)


@pytest.mark.parametrize(
    "fields",
    [
        {"summary": "Özel parola token=ayikla"},
        {"summary": "Gösterge 192.0.2.1"},
        {"summary": "Özel URL https://example.org/path"},
        {"summary": "satır\niçinde"},
        {"evidence": ["file:docs/../.env"]},
        {"evidence": ["file:config/private-list.txt"]},
        {"evidence": ["event:1"]},
        {"result": "unknown"},
    ],
)
def test_audit_rejects_invalid(tmp_path, fields):
    path = tmp_path / "audit.jsonl"
    with pytest.raises(ValueError):
        record(path, **fields)
    assert not path.exists() and not path.with_suffix(".lock").exists()


def test_export_is_scoped_and_offline(tmp_path, monkeypatch):
    for name in memory.START + memory.DETAIL:
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("# Genel not\n" + "içerik " * 20)
    (tmp_path / ".env").write_text("HIDDEN_TEST_VALUE")
    (tmp_path / "memory-bank/private.md").write_text("HIDDEN_TEST_VALUE")
    monkeypatch.setattr(memory, "ROOT", tmp_path)
    path = tmp_path / "audit.jsonl"
    for _ in range(6):
        record(path)
    data = memory.verify(path.read_bytes())
    brief = memory.context(data, False, False)
    full = memory.context(data, True, True)
    assert "HIDDEN_TEST_VALUE" not in brief + full
    assert len(json.loads(full)["events"]) == 6
    assert len(json.loads(full)["documents"]) == len(memory.START + memory.DETAIL)
    assert "- 1 ·" not in brief
    assert json.loads(full)["head"] is None


def test_audit_refuses_parallel_writer(tmp_path):
    path = tmp_path / "audit.jsonl"
    path.with_suffix(".lock").mkdir()
    with pytest.raises(FileExistsError):
        record(path)
    assert not path.exists()


def test_memory_integrity():
    assert memory.documents(memory.START + memory.DETAIL)
    assert memory.verify(memory.LOG.read_bytes())

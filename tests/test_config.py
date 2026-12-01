import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_registry_and_lock_are_valid():
    registry = json.loads((ROOT / "config/stack-registry.json").read_text())
    lock = json.loads((ROOT / "config/sources.lock.json").read_text())
    assert len(registry["categories"]) == 10
    ids = {item["id"] for item in registry["categories"]}
    assert len(ids) == 10
    assert all(dest["stack"] in ids for repo in lock["repositories"] for dest in repo["destinations"])
    assert all(len(repo["commit"]) == 40 for repo in lock["repositories"])


def test_selected_stacks_have_pinned_sources():
    registry = json.loads((ROOT / "config/stack-registry.json").read_text())
    lock = json.loads((ROOT / "config/sources.lock.json").read_text())
    sourced = {dest["stack"] for repo in lock["repositories"] for dest in repo["destinations"]}
    assert {item["id"] for item in registry["categories"]} <= sourced

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read_json(rel_path: str) -> dict:
    return json.loads((ROOT / rel_path).read_text(encoding="utf-8"))


def test_registry_and_lock_are_valid():
    registry = _read_json("config/stack-registry.json")
    lock = _read_json("config/sources.lock.json")
    assert len(registry["categories"]) == 10
    ids = {item["id"] for item in registry["categories"]}
    assert len(ids) == 10
    assert all(dest["stack"] in ids for repo in lock["repositories"] for dest in repo["destinations"])
    assert all(len(repo["commit"]) == 40 for repo in lock["repositories"])


def test_selected_stacks_have_pinned_sources():
    registry = _read_json("config/stack-registry.json")
    lock = _read_json("config/sources.lock.json")
    sourced = {dest["stack"] for repo in lock["repositories"] for dest in repo["destinations"]}
    assert {item["id"] for item in registry["categories"]} <= sourced


def test_registry_policy_and_skill_roots_are_harness_neutral():
    registry = _read_json("config/stack-registry.json")
    policy = registry["policy"]
    assert policy == {
        "dynamic_discovery": False,
        "automatic_stack_installation_at_runtime": False,
        "one_primary_category": True,
        "fresh_subagent_context": True,
        "load_all_stacks_into_parent_context": False,
        "supporting_stacks_only_when_needed": True,
    }
    for cat in registry["categories"]:
        assert "skills_root" not in cat, f"{cat['id']} should use skill_roots"
        roots = cat["skill_roots"]
        assert isinstance(roots, list) and len(roots) >= 1
        for root in roots:
            assert root.startswith(f"stacks/{cat['id']}/vendor/"), f"{cat['id']} root {root} leaks outside vendor"
            assert not root.startswith("adapters/"), f"{cat['id']} root {root} leaks adapter path"


def test_routing_rules_cover_all_categories():
    registry = _read_json("config/stack-registry.json")
    routing = _read_json("config/routing-rules.json")
    reg_ids = {item["id"] for item in registry["categories"]}
    rule_ids = [rule["category"] for rule in routing["rules"]]
    assert len(rule_ids) == len(reg_ids)
    assert set(rule_ids) == reg_ids
    assert all(rule.get("when") for rule in routing["rules"])
    assert isinstance(routing.get("boundaries"), list) and len(routing["boundaries"]) > 0


def test_harnesses_config_is_valid():
    harnesses = _read_json("config/harnesses.json")["harnesses"]
    by_id = {h["id"]: h for h in harnesses}
    for harness_id in ("pi", "claude-code", "antigravity", "codex"):
        assert harness_id in by_id
        assert (ROOT / by_id[harness_id]["adapter"]).is_dir()


def test_codex_adapter_structure():
    base = ROOT / "adapters" / "codex"
    assert (base / "skills" / "universal-stack-router" / "SKILL.md").is_file()
    assert (base / "skills" / "ui-ux-pro-max" / "SKILL.md").is_file()
    assert (base / "README.md").is_file()


def test_antigravity_adapter_structure():
    base = ROOT / "adapters" / "antigravity"
    manifest = json.loads((base / "plugin.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "universal-stack"
    assert (base / "skills" / "universal-stack-router" / "SKILL.md").is_file()
    assert (base / "skills" / "ui-ux-pro-max" / "SKILL.md").is_file()


def test_claude_code_adapter_structure():
    base = ROOT / "adapters" / "claude-code"
    plugin = json.loads((base / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert plugin["name"] == "universal-stack"
    assert (base / "skills" / "universal-stack-router" / "SKILL.md").is_file()
    assert (base / "skills" / "ui-ux-pro-max" / "SKILL.md").is_file()

    expected_tools = {
        "specialist-readonly.md": {"Read", "Grep", "Glob"},
        "specialist-runner.md": {"Read", "Grep", "Glob", "Bash"},
        "specialist-implementer.md": {"Read", "Edit", "Write", "Bash", "Grep", "Glob"},
    }
    for filename, tools in expected_tools.items():
        text = (base / "agents" / filename).read_text(encoding="utf-8")
        tools_line = next(line for line in text.splitlines() if line.startswith("tools:"))
        parsed = {t.strip() for t in tools_line.split(":", 1)[1].split(",")}
        assert parsed == tools, f"{filename} tools mismatch: {parsed}"


def test_capabilities_and_result_contract_are_declared():
    registry = _read_json("config/stack-registry.json")
    contract_path = ROOT / registry["result_contract"]
    assert contract_path.is_file()
    schema = json.loads(contract_path.read_text(encoding="utf-8"))
    assert set(schema["required"]) == {
        "result",
        "evidence",
        "assumptions",
        "risks",
        "open_questions",
        "recommended_next_action",
    }

    allowed = {"read", "search", "write", "shell", "browser", "external_confirmation_required"}
    read_only_categories = {"research", "documentation", "security"}
    for cat in registry["categories"]:
        caps = cat.get("capabilities")
        assert isinstance(caps, list) and len(caps) >= 1, f"{cat['id']} missing capabilities"
        assert set(caps) <= allowed, f"{cat['id']} has unknown capabilities: {set(caps) - allowed}"
        if cat["id"] in read_only_categories:
            assert "write" not in caps, f"{cat['id']} should not have write capability"


def test_routing_rules_declare_direct_handle():
    routing = _read_json("config/routing-rules.json")
    direct = routing.get("direct_handle")
    assert isinstance(direct, dict)
    assert direct.get("when") and direct.get("action")

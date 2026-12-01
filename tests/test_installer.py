import json
from pathlib import Path
import pytest

from scripts import install_stacks


def test_merge_install_state_preserves_other_stacks(tmp_path: Path):
    state_file = tmp_path / ".stack-install-state.json"
    initial = {
        "version": 1,
        "installed": [
            {"source": "pstack", "commit": "a" * 40, "stack": "software-engineering", "path": "vendor/pstack"},
            {"source": "magnus-agent-skills", "commit": "b" * 40, "stack": "research", "path": "vendor/research-methodology"},
        ],
    }
    state_file.write_text(json.dumps(initial), encoding="utf-8")

    updated = install_stacks.merge_install_state(
        state_file,
        selected={"research"},
        new_entries=[
            {"source": "magnus-agent-skills", "commit": "c" * 40, "stack": "research", "path": "vendor/research-methodology"},
        ],
    )

    by_stack = {item["stack"]: item for item in updated["installed"]}
    assert set(by_stack) == {"software-engineering", "research"}
    assert by_stack["software-engineering"]["commit"] == "a" * 40
    assert by_stack["research"]["commit"] == "c" * 40


def test_parse_skill_frontmatter_handles_folded_description(tmp_path: Path):
    skill = tmp_path / "SKILL.md"
    skill.write_text(
        "---\n"
        "name: research-methodology\n"
        "description: >-\n"
        "  Plan, conduct, and\n"
        "  synthesize research.\n"
        "license: MIT\n"
        "---\n"
        "# Body\n",
        encoding="utf-8",
    )
    meta = install_stacks.parse_skill_frontmatter(skill)
    assert meta["name"] == "research-methodology"
    assert meta["description"] == "Plan, conduct, and synthesize research."


def test_write_skill_index_lists_installed_skills(tmp_path: Path):
    skill_dir = tmp_path / "stacks" / "qa" / "vendor" / "qa-skills" / "skills" / "api-testing"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("---\nname: api-testing\ndescription: Test APIs.\n---\n", encoding="utf-8")

    category = {
        "id": "qa",
        "skill_roots": ["stacks/qa/vendor/qa-skills/skills"],
    }
    index_path = install_stacks.write_skill_index(category, root=tmp_path, dry_run=False)
    data = json.loads(index_path.read_text(encoding="utf-8"))
    assert data["category"] == "qa"
    assert data["skills"] == [
        {
            "name": "api-testing",
            "description": "Test APIs.",
            "path": "stacks/qa/vendor/qa-skills/skills/api-testing/SKILL.md",
        }
    ]


def test_copy_source_missing_raises_and_dry_run_skips(tmp_path: Path):
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    dest = tmp_path / "dest" / "LICENSE"

    install_stacks.copy_source(checkout, "LICENSE", dest, dry_run=True)
    assert not dest.exists()

    with pytest.raises(FileNotFoundError):
        install_stacks.copy_source(checkout, "LICENSE", dest, dry_run=False)

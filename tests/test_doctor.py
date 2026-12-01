import json
from pathlib import Path

from scripts import doctor


def test_run_doctor_passes_when_core_and_stacks_exist(tmp_path: Path):
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir()
    for rel in doctor.CORE_FILES:
        name = Path(rel).name
        if name == "stack-registry.json":
            (cfg_dir / name).write_text(
                json.dumps({
                    "categories": [
                        {"id": "research", "skill_roots": ["stacks/research/vendor/rm"]},
                    ]
                }),
                encoding="utf-8",
            )
        else:
            (cfg_dir / name).write_text("{}", encoding="utf-8")

    (tmp_path / "stacks" / "research" / "vendor" / "rm").mkdir(parents=True)
    lic_dir = tmp_path / "stacks" / "research" / "licenses"
    lic_dir.mkdir(parents=True)
    (lic_dir / "LICENSE").write_text("MIT", encoding="utf-8")
    (tmp_path / "stacks" / "research" / "skill-index.json").write_text(
        json.dumps({"skills": [{"name": "rm"}]}), encoding="utf-8"
    )
    (tmp_path / ".stack-install-state.json").write_text("{}", encoding="utf-8")

    report = doctor.run_doctor(tmp_path)
    assert report["ok"] is True
    assert report["core_missing"] == []
    assert report["stacks"][0]["indexed_skills"] == 1


def test_run_doctor_fails_when_stack_root_missing(tmp_path: Path):
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir()
    for rel in doctor.CORE_FILES:
        name = Path(rel).name
        if name == "stack-registry.json":
            (cfg_dir / name).write_text(
                json.dumps({
                    "categories": [
                        {"id": "research", "skill_roots": ["stacks/research/vendor/rm"]},
                    ]
                }),
                encoding="utf-8",
            )
        else:
            (cfg_dir / name).write_text("{}", encoding="utf-8")

    report = doctor.run_doctor(tmp_path)
    assert report["ok"] is False
    assert report["stacks"][0]["ok"] is False
    assert report["stacks"][0]["missing_roots"] == ["stacks/research/vendor/rm"]

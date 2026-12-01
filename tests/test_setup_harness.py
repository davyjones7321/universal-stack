from pathlib import Path

from scripts import setup_harness


def test_setup_codex_dry_run_makes_no_files(tmp_path: Path):
    fake_home = tmp_path / "home"
    setup_harness.setup_codex(home=fake_home, dry_run=True)
    assert not (fake_home / ".codex").exists()


def test_setup_antigravity_copies_files_without_env_mutation(tmp_path: Path, monkeypatch):
    fake_home = tmp_path / "home"
    called = []
    monkeypatch.setattr(setup_harness, "set_user_env_root", lambda root, dry_run=False: called.append(root))

    setup_harness.setup_antigravity(home=fake_home, dry_run=False)
    dest = fake_home / ".gemini" / "config" / "plugins" / "universal-stack"
    assert (dest / "plugin.json").is_file()
    assert (dest / "skills" / "universal-stack-router" / "SKILL.md").is_file()
    assert (dest / "skills" / "ui-ux-pro-max" / "SKILL.md").is_file()
    assert len(called) == 1

import os
from unittest import mock

import pytest

import core


def test_find_app_plain_layout(tmp_path, monkeypatch):
    app_dir = tmp_path / "crossword"
    app_dir.mkdir()
    star = app_dir / "crossword.star"
    star.write_text("# star")
    monkeypatch.setenv("PIXIE_APPS_DIR", str(tmp_path))

    found_dir, found_star = core.find_app("crossword")

    assert found_dir == str(app_dir)
    assert found_star == str(star)


def test_find_app_tidbyt_prefixed_layout(tmp_path, monkeypatch):
    app_dir = tmp_path / "tidbyt-letterboxd"
    app_dir.mkdir()
    star = app_dir / "letterboxd.star"
    star.write_text("# star")
    monkeypatch.setenv("PIXIE_APPS_DIR", str(tmp_path))

    found_dir, found_star = core.find_app("letterboxd")

    assert found_dir == str(app_dir)
    assert found_star == str(star)


def test_find_app_missing_returns_none(tmp_path, monkeypatch):
    monkeypatch.setenv("PIXIE_APPS_DIR", str(tmp_path))

    assert core.find_app("nope") == (None, None)


def _make_app(tmp_path, monkeypatch, name="crossword"):
    app_dir = tmp_path / name
    app_dir.mkdir()
    (app_dir / f"{name}.star").write_text("# star")
    monkeypatch.setenv("PIXIE_APPS_DIR", str(tmp_path))
    monkeypatch.setenv("TIDBYT_DEVICE_ID", "dev123")
    monkeypatch.setenv("TIDBYT_TOKEN", "tok456")
    return app_dir


def test_render_and_push_builds_expected_commands(tmp_path, monkeypatch):
    _make_app(tmp_path, monkeypatch)
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        return mock.Mock(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(core.subprocess, "run", fake_run)

    ok = core.render_and_push("crossword", ["timezone=America/Chicago"])

    assert ok is True
    render_cmd, push_cmd = calls
    assert render_cmd[:2] == ["pixlet", "render"]
    assert "timezone=America/Chicago" in render_cmd
    assert "-o" in render_cmd and "-m" in render_cmd
    assert push_cmd[:2] == ["pixlet", "push"]
    assert "dev123" in push_cmd
    assert push_cmd[push_cmd.index("-t") + 1] == "tok456"
    assert push_cmd[push_cmd.index("--installation-id") + 1] == "crossword"


def test_render_and_push_uses_installation_id_override(tmp_path, monkeypatch):
    _make_app(tmp_path, monkeypatch)
    calls = []
    monkeypatch.setattr(
        core.subprocess, "run",
        lambda cmd, **kw: calls.append(cmd) or mock.Mock(returncode=0, stdout="", stderr=""),
    )

    core.render_and_push("crossword", [], installation_id="custom-id")

    push = calls[1]
    assert push[push.index("--installation-id") + 1] == "custom-id"


def test_render_and_push_missing_device_id_raises(tmp_path, monkeypatch):
    _make_app(tmp_path, monkeypatch)
    monkeypatch.delenv("TIDBYT_DEVICE_ID")

    with pytest.raises(core.PixieError):
        core.render_and_push("crossword", [])


def test_render_and_push_missing_app_raises(tmp_path, monkeypatch):
    monkeypatch.setenv("PIXIE_APPS_DIR", str(tmp_path))
    monkeypatch.setenv("TIDBYT_DEVICE_ID", "dev123")
    monkeypatch.setenv("TIDBYT_TOKEN", "tok456")

    with pytest.raises(core.PixieError):
        core.render_and_push("ghost", [])


def test_render_and_push_cleans_up_tempdir_on_render_failure(tmp_path, monkeypatch):
    _make_app(tmp_path, monkeypatch)
    seen_dirs = []

    def fake_run(cmd, **kwargs):
        if cmd[:2] == ["pixlet", "render"]:
            # capture the temp dir referenced by -o <dir>/file.webp
            out = cmd[cmd.index("-o") + 1]
            seen_dirs.append(os.path.dirname(out))
            raise core.subprocess.CalledProcessError(1, cmd, output="", stderr="boom")
        return mock.Mock(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(core.subprocess, "run", fake_run)

    ok = core.render_and_push("crossword", [])

    assert ok is False
    assert seen_dirs and not os.path.exists(seen_dirs[0])  # tempdir removed

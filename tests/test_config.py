import pytest

import config


def _write(tmp_path, text):
    p = tmp_path / "pixie.yml"
    p.write_text(text)
    return str(p)


def test_loads_minimal_job(tmp_path):
    path = _write(tmp_path, """
jobs:
  - app: crossword
    schedule: "0 * * * *"
""")
    jobs = config.load_config(path)

    assert len(jobs) == 1
    job = jobs[0]
    assert job.app == "crossword"
    assert job.schedule == "0 * * * *"
    assert job.render_args == []
    assert job.installation_id == "crossword"  # defaults to app


def test_builds_render_args_from_map(tmp_path):
    path = _write(tmp_path, """
jobs:
  - app: letterboxd
    schedule: "0 0 * * *"
    args:
      username: rspeicher
""")
    jobs = config.load_config(path)

    assert jobs[0].render_args == ["username=rspeicher"]


def test_interpolates_env_in_args(tmp_path, monkeypatch):
    monkeypatch.setenv("PLEX_TOKEN", "secret-xyz")
    path = _write(tmp_path, """
jobs:
  - app: plex
    schedule: "0 * * * *"
    args:
      plex_token: ${PLEX_TOKEN}
""")
    jobs = config.load_config(path)

    assert jobs[0].render_args == ["plex_token=secret-xyz"]


def test_missing_env_var_raises(tmp_path, monkeypatch):
    monkeypatch.delenv("PLEX_TOKEN", raising=False)
    path = _write(tmp_path, """
jobs:
  - app: plex
    schedule: "0 * * * *"
    args:
      plex_token: ${PLEX_TOKEN}
""")
    with pytest.raises(config.ConfigError):
        config.load_config(path)


def test_installation_id_override(tmp_path):
    path = _write(tmp_path, """
jobs:
  - app: plex
    schedule: "0 * * * *"
    installation_id: plex-custom
""")
    assert config.load_config(path)[0].installation_id == "plex-custom"


def test_missing_app_raises(tmp_path):
    path = _write(tmp_path, """
jobs:
  - schedule: "0 * * * *"
""")
    with pytest.raises(config.ConfigError):
        config.load_config(path)


def test_missing_schedule_raises(tmp_path):
    path = _write(tmp_path, """
jobs:
  - app: crossword
""")
    with pytest.raises(config.ConfigError):
        config.load_config(path)


def test_missing_file_raises(tmp_path):
    with pytest.raises(config.ConfigError):
        config.load_config(str(tmp_path / "nope.yml"))


def test_no_jobs_key_raises(tmp_path):
    path = _write(tmp_path, "other: 1\n")
    with pytest.raises(config.ConfigError):
        config.load_config(path)

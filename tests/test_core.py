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

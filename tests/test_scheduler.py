from unittest import mock

import pytest

import scheduler
from config import Job


def test_require_env_passes_when_set(monkeypatch):
    monkeypatch.setenv("TIDBYT_DEVICE_ID", "dev")
    monkeypatch.setenv("TIDBYT_TOKEN", "tok")
    scheduler.require_env()  # should not raise


def test_require_env_raises_when_missing(monkeypatch):
    monkeypatch.delenv("TIDBYT_DEVICE_ID", raising=False)
    monkeypatch.delenv("TIDBYT_TOKEN", raising=False)
    with pytest.raises(SystemExit):
        scheduler.require_env()


def test_build_scheduler_registers_one_job_per_entry():
    jobs = [
        Job(app="crossword", schedule="0 * * * *", installation_id="crossword"),
        Job(app="plex", schedule="*/5 * * * *", installation_id="plex"),
    ]
    sched = scheduler.build_scheduler(jobs)

    ids = {j.id for j in sched.get_jobs()}
    assert ids == {"crossword", "plex"}


def test_run_job_invokes_core(monkeypatch):
    job = Job(
        app="plex",
        schedule="0 * * * *",
        installation_id="plex-id",
        render_args=["mode=recently_added"],
    )
    called = {}

    def fake_render(app, render_args, installation_id):
        called["args"] = (app, render_args, installation_id)
        return True

    monkeypatch.setattr(scheduler.core, "render_and_push", fake_render)

    scheduler.run_job(job)

    assert called["args"] == ("plex", ["mode=recently_added"], "plex-id")


def test_run_job_swallows_pixie_error(monkeypatch):
    job = Job(app="plex", schedule="0 * * * *", installation_id="plex")

    def boom(*a, **k):
        raise scheduler.core.PixieError("nope")

    monkeypatch.setattr(scheduler.core, "render_and_push", boom)

    scheduler.run_job(job)  # must not raise

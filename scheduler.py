import os

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

import core
from config import ConfigError, load_config

CONFIG_PATH = os.getenv("PIXIE_CONFIG", "/pixie.yml")


def require_env():
    """Fail fast if the device credentials are not present."""
    missing = [v for v in ("TIDBYT_DEVICE_ID", "TIDBYT_TOKEN") if not os.getenv(v)]
    if missing:
        raise SystemExit(
            f"Missing required environment variables: {', '.join(missing)}"
        )


def run_job(job):
    """Run a single job; log and swallow render/push errors so the loop survives."""
    print(f"--- Running job '{job.installation_id}' (app={job.app}) ---")
    try:
        core.render_and_push(job.app, job.render_args, job.installation_id)
    except core.PixieError as e:
        print(f"x Job '{job.installation_id}' error: {e}")


def build_scheduler(jobs):
    """Register every job on a cron trigger. Returns the (unstarted) scheduler."""
    sched = BlockingScheduler()
    for job in jobs:
        sched.add_job(
            run_job,
            CronTrigger.from_crontab(job.schedule),
            args=[job],
            id=job.installation_id,
        )
    return sched


def main():
    require_env()
    try:
        jobs = load_config(CONFIG_PATH)
    except ConfigError as e:
        raise SystemExit(f"Config error: {e}")
    if not jobs:
        raise SystemExit("No jobs defined in config")

    sched = build_scheduler(jobs)
    print(f"Scheduled {len(jobs)} job(s):")
    for job in jobs:
        print(f"  - {job.installation_id} (app={job.app}, schedule='{job.schedule}')")
    sched.start()


if __name__ == "__main__":
    main()

import os
import re
from dataclasses import dataclass, field

import yaml

ENV_PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


class ConfigError(Exception):
    """Raised for any problem loading or validating pixie.yml."""


@dataclass
class Job:
    app: str
    schedule: str
    installation_id: str
    render_args: list = field(default_factory=list)


def _interpolate(value):
    """Substitute ${VAR} references from the environment. Missing var -> error."""
    def repl(match):
        name = match.group(1)
        env_val = os.getenv(name)
        if env_val is None:
            raise ConfigError(
                f"Environment variable '{name}' referenced in config is not set"
            )
        return env_val

    return ENV_PATTERN.sub(repl, str(value))


def load_config(path):
    """Load pixie.yml into a list[Job]. Raises ConfigError on any problem."""
    try:
        with open(path) as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        raise ConfigError(f"Config file not found: {path}")
    except yaml.YAMLError as e:
        raise ConfigError(f"Could not parse config: {e}")

    if not isinstance(data, dict) or "jobs" not in data:
        raise ConfigError("Config must contain a top-level 'jobs' list")

    jobs = []
    for i, raw in enumerate(data["jobs"], start=1):
        app = raw.get("app")
        schedule = raw.get("schedule")
        if not app:
            raise ConfigError(f"Job #{i} is missing required 'app'")
        if not schedule:
            raise ConfigError(f"Job '{app}' is missing required 'schedule'")

        args = raw.get("args") or {}
        render_args = [f"{k}={_interpolate(v)}" for k, v in args.items()]
        installation_id = raw.get("installation_id") or app

        jobs.append(
            Job(
                app=app,
                schedule=schedule,
                installation_id=installation_id,
                render_args=render_args,
            )
        )
    return jobs

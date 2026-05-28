import os
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent


def apps_dir():
    """Root directory containing app folders. Configurable for containers."""
    return Path(os.getenv("PIXIE_APPS_DIR", str(SCRIPT_DIR / "apps")))


def find_app(app_name):
    """Find the app directory and .star file, trying both layouts."""
    base = apps_dir()
    candidates = [
        (base / app_name, base / app_name / f"{app_name}.star"),
        (base / f"tidbyt-{app_name}", base / f"tidbyt-{app_name}" / f"{app_name}.star"),
    ]
    for app_path, star_file in candidates:
        if app_path.exists() and star_file.exists():
            return str(app_path), str(star_file)
    return None, None

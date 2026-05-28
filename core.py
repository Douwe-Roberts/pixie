import os
import subprocess
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent


class PixieError(Exception):
    """Raised for unrecoverable render/push problems (bad env, missing app)."""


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


def run_command(cmd, description):
    """Run a command (argv list, no shell), printing progress. True on success."""
    print(f"{description}...")
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"* {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"x Error: {description} failed")
        if e.stdout:
            print(f"stdout: {e.stdout}")
        if e.stderr:
            print(f"stderr: {e.stderr}")
        return False


def render_and_push(app_name, render_args=None, installation_id=None):
    """Render an app with pixlet and push it to the configured Tidbyt device.

    render_args is a list of "key=value" strings passed to `pixlet render`.
    installation_id defaults to app_name (today's CLI behavior).
    Commands run as argv lists (no shell) so secret values in render_args
    cannot be interpreted as shell metacharacters.
    Renders into a temp dir so the apps directory is never written to; the
    temp dir is always removed, on success or failure.
    """
    render_args = render_args or []
    installation_id = installation_id or app_name

    device_id = os.getenv("TIDBYT_DEVICE_ID")
    if not device_id:
        raise PixieError("TIDBYT_DEVICE_ID environment variable is required")
    token = os.getenv("TIDBYT_TOKEN")
    if not token:
        raise PixieError("TIDBYT_TOKEN environment variable is required")

    app_dir, star_file = find_app(app_name)
    if not app_dir or not star_file:
        raise PixieError(
            f"App '{app_name}' not found. Expected one of:\n"
            f"  - {apps_dir()}/{app_name}/{app_name}.star\n"
            f"  - {apps_dir()}/tidbyt-{app_name}/{app_name}.star"
        )

    print(f"Found app: {star_file}")

    with tempfile.TemporaryDirectory() as tmp:
        webp_file = os.path.join(tmp, f"{app_name}.webp")
        render_cmd = ["pixlet", "render", star_file, *render_args, "-o", webp_file, "-m", "1"]
        if not run_command(render_cmd, f"Rendering {app_name}"):
            return False

        push_cmd = [
            "pixlet", "push", device_id, webp_file,
            "-t", token, "--background", "--installation-id", installation_id,
        ]
        return run_command(push_cmd, f"Pushing {app_name} to device {device_id}")

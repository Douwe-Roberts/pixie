# Pixie

A simple CLI tool that wraps [pixlet](https://github.com/tidbyt/pixlet) to render and push
[Tidbyt](https://tidbyt.com/) apps in a single command.

## Prerequisites

- [pixlet](https://github.com/tidbyt/pixlet) installed and on your `PATH`
- Python 3
- Environment variables:
  - `TIDBYT_DEVICE_ID` — your Tidbyt device ID
  - `TIDBYT_TOKEN` — your Tidbyt API token

## Usage

```
./pixie <app_name> [render_args...]
```

Pixie looks for your app's `.star` file in either `apps/<app_name>/` or `apps/tidbyt-<app_name>/`, renders it with
pixlet, and pushes the result to your Tidbyt.

### Examples

```bash
./pixie crossword
./pixie letterboxd username=rspeicher
```

Render arguments are passed directly to `pixlet render`.

## Running on a schedule with Docker

Instead of host cron, run pixie as a container that schedules each app from a
mounted `pixie.yml`.

### 1. Provide the apps

Mount a directory of app definitions at `/apps`. By default compose mounts
`./apps`; point it anywhere by editing the `volumes` entry. Each app resolves to
`apps/<name>/<name>.star` or `apps/tidbyt-<name>/<name>.star`.

### 2. Configure secrets

Copy the example and fill in your device credentials and any app secrets:

```bash
cp .env.example .env
```

```bash
TIDBYT_DEVICE_ID="..."
TIDBYT_TOKEN="..."
PLEX_URL="http://my-nas:32400"
PLEX_TOKEN="..."
```

### 3. Define schedules

Copy the example and edit it:

```bash
cp pixie.yml.example pixie.yml
```

Each job sets an `app`, a cron `schedule`, and optional `args`. Secret args use
`${ENV_VAR}` and are filled from the container environment — secrets never live
in `pixie.yml`. An optional `installation_id` overrides the Tidbyt installation
id (it defaults to the app name).

### 4. Run it

```bash
docker compose up -d --build
docker compose logs -f
```

The container schedules every job and logs each render/push. A missing app or a
failed render is logged and retried on the next tick; a missing
`TIDBYT_DEVICE_ID`/`TIDBYT_TOKEN` or an unset `${VAR}` stops startup with a
clear error.

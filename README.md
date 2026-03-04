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

FROM python:3.13-slim

# Install pixlet (binary sits at the tarball root).
# TARGETARCH is auto-populated by BuildKit (amd64/arm64) and matches pixlet's
# release naming, so the image builds correctly on both arm64 and amd64 hosts.
ARG PIXLET_VERSION=0.34.0
ARG TARGETARCH
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates \
    && curl -fsSL "https://github.com/tidbyt/pixlet/releases/download/v${PIXLET_VERSION}/pixlet_${PIXLET_VERSION}_linux_${TARGETARCH}.tar.gz" \
        -o /tmp/pixlet.tar.gz \
    && tar -xzf /tmp/pixlet.tar.gz -C /usr/local/bin pixlet \
    && rm /tmp/pixlet.tar.gz \
    && apt-get purge -y curl \
    && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

# Install uv.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Install Python deps first for layer caching.
COPY pyproject.toml uv.lock ./
RUN uv sync --no-dev --frozen

# Application code.
COPY core.py config.py scheduler.py pixie ./

ENV PYTHONUNBUFFERED=1 \
    PIXIE_APPS_DIR=/apps \
    PIXIE_CONFIG=/pixie.yml

CMD ["uv", "run", "--no-dev", "python", "scheduler.py"]

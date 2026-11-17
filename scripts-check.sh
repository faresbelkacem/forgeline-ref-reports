#!/bin/sh
# Runs the stored commands in a clean container (E0.S11 end-to-end check).
set -eu
cd "$(dirname "$0")"
docker run --rm --name forgeline-e0s11-stored-commands -v "$PWD":/src:ro \
  ghcr.io/astral-sh/uv:python3.13-bookworm-slim sh -c '
    cp -r /src /work && cd /work && rm -rf .venv &&
    uv sync && uv run ruff check && uv run pytest &&
    (timeout 5 uv run python -m reports || [ $? -eq 124 ])'

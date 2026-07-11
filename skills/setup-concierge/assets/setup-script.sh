#!/bin/bash
# Example cloud-environment SETUP SCRIPT for Claude Code on the web.
# Paste this into your environment's "Setup script" field (web UI), adapting to your repo.
#
# It runs as root on Ubuntu 24.04, BEFORE Claude Code launches, only when no cached
# environment exists yet. Its filesystem output is cached (~7 days), so installs here
# don't repeat every session. Keep total runtime under ~5 minutes.
#
# Do NOT reinstall pre-installed tools (Python, Node 20/21/22, Ruby, Go, Rust, Docker,
# PostgreSQL 16, Redis 7, git, jq, ripgrep, ...). Only add what's missing.
#
# A non-zero exit fails session start — append `|| true` to non-critical commands.

set -uo pipefail

# --- System packages the base image lacks (example: the gh CLI) ---
# apt update && apt install -y gh || true

# --- Project dependencies (uncomment what applies) ---
# npm install || true
# pip install -r requirements.txt || true
# bundle install || true
# go mod download || true

# --- Pre-pull Docker images so they're cached on disk for later sessions ---
# docker compose pull || true

# Services (postgres/redis) are installed but NOT started here — the cache stores
# files, not running processes. Start them per session instead:
#   service postgresql start
#   service redis-server start

echo "Setup script complete."

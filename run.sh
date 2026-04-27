#!/usr/bin/env bash
# Starts the Abona AI Bot on port 8000 (Mac/Linux).
set -e
cd "$(dirname "$0")/bot"
uvicorn main:app --reload --port 8000

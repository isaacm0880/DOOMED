#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if ! command -v ffmpeg >/dev/null; then
 echo 'Install FFmpeg first. CachyOS/Arch: sudo pacman -S ffmpeg'; exit 1
fi
if [ ! -d .venv ]; then python3 -m venv .venv; fi
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python server.py "$@"

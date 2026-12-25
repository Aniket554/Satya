#!/bin/sh
# Thin wrapper kept for Mac/Linux habits; the logic lives in release_check.py (which also works on Windows).
exec "${PYTHON:-python3}" "$(dirname "$0")/release_check.py" "$@"

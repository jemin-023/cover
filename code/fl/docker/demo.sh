#!/bin/sh
# One-line wrapper: all logic is in demo_driver.py (keys via termios on Linux/macOS).
exec python3 "$(dirname "$0")/demo_driver.py" "$@"

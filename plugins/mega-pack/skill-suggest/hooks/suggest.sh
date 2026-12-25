#!/bin/sh
# Run the prompt hook with the first Python 3.11+ found (tomllib is required).
# macOS ships Python 3.9, so a bare `python3` isn't enough on a fresh Mac.
# No suitable Python: exit 0 silently so the prompt is never blocked.
script="$(dirname "$0")/../scripts/suggest.py"
for py in /opt/homebrew/bin/python3 /opt/homebrew/bin/python3.14 /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3.12 /opt/homebrew/bin/python3.11 /usr/local/bin/python3 python3.14 python3.13 python3.12 python3.11 "$HOME/.local/bin/python3" python3; do
  command -v "$py" >/dev/null 2>&1 || continue
  if "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    exec "$py" -I -B "$script"
  fi
done
exit 0

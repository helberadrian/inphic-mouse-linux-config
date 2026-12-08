#!/bin/bash
# Write inphic-mouse-linux.desktop with an absolute Exec path for Cinnamon / Nemo.
# Relative Exec= lines are rejected when the .desktop file lives inside the checkout.

set -eu

root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
template="$root/inphic-mouse-linux.desktop.in"
dest="$root/inphic-mouse-linux.desktop"
launcher="$root/inphic-mouse-linux-run"

if [ ! -f "$template" ] || [ ! -f "$launcher" ]; then
    echo "Missing $template or $launcher." >&2
    exit 1
fi

chmod 755 "$launcher"
sed "s|@REPO_ROOT@|$root|g" "$template" > "$dest"
chmod 755 "$dest"

if command -v gio >/dev/null 2>&1; then
    gio set "$dest" metadata::trusted true 2>/dev/null || true
fi

if command -v desktop-file-validate >/dev/null 2>&1; then
    desktop-file-validate "$dest"
fi

echo "Wrote $dest"
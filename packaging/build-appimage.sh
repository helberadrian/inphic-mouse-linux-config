#!/bin/bash
# Build an AppImage. It carries the application files and uses the system
# Python and GTK, which the curl installer provides.
# The result is dist/INPHIC_Mouse_Linux_Config-<version>-x86_64.AppImage

set -eu

root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
version=$(cat "$root/packaging/version")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
appdir="$work/AppDir"

bash "$root/install.sh" --stage "$appdir/usr"
# The desktop entry inside the AppImage must call the bundled launcher.
sed -i \
    -e "s|^Exec=.*|Exec=inphic-mouse-linux-config|" \
    -e "s|^Icon=.*|Icon=inphic-mouse-linux|" \
    "$appdir/usr/share/applications/inphic-mouse-linux.desktop"
cp "$appdir/usr/share/applications/inphic-mouse-linux.desktop" \
    "$appdir/inphic-mouse-linux.desktop"

python3 - << PY
import struct, zlib
from pathlib import Path
width = height = 64
rows = []
for y in range(height):
    row = bytearray([0])
    for x in range(width):
        dx, dy = x - 32, y - 32
        inside = dx * dx + dy * dy <= 28 * 28
        row.extend((36, 99, 166, 255) if inside else (0, 0, 0, 0))
    rows.append(row)
raw = b"".join(rows)
def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(raw, 9))
png += chunk(b"IEND", b"")
path = Path("$appdir/inphic-mouse-linux.png")
path.write_bytes(png)
Path("$appdir/.DirIcon").write_bytes(png)
PY

cat > "$appdir/AppRun" << 'EOF'
#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
export PATH="$here/usr/bin:$PATH"
exec "$here/usr/bin/inphic-mouse-linux-config" "$@"
EOF
chmod 755 "$appdir/AppRun"

tool="$work/appimagetool"
arch=$(uname -m)
curl -fsSL "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-${arch}.AppImage" -o "$tool"
chmod 755 "$tool"
mkdir -p "$root/dist"
output="$root/dist/INPHIC_Mouse_Linux_Config-${version}-${arch}.AppImage"
APPIMAGE_EXTRACT_AND_RUN=1 ARCH="$arch" "$tool" "$appdir" "$output"
echo "Built $output"

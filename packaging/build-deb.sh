#!/bin/bash
# Build a Debian package. Run on Debian, Ubuntu, or Linux Mint.
# The result is dist/inphic-mouse-linux-config_<version>_all.deb

set -eu

root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
version=$(cat "$root/packaging/version")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
pkg="$work/pkg"

bash "$root/install.sh" --stage "$pkg/usr"

mkdir -p "$pkg/DEBIAN"
cat > "$pkg/DEBIAN/control" << EOF
Package: inphic-mouse-linux-config
Version: $version
Section: utils
Priority: optional
Architecture: all
Depends: python3 (>= 3.10), python3-gi, gir1.2-gtk-3.0
Maintainer: helberadrian <69219589+helberadrian@users.noreply.github.com>
Homepage: https://github.com/helberadrian/inphic-mouse-linux-config
Description: Configure HS6219-family INPHIC mice on Linux
 GTK window for lights, DPI, profiles, and sleep. One Save writes the
 whole configuration. The mouse must use the HS6219 protocol.
EOF
cat > "$pkg/DEBIAN/postinst" << 'EOF'
#!/bin/sh
set -e
if [ "$1" = configure ] && command -v udevadm >/dev/null 2>&1; then
    udevadm control --reload-rules || true
    udevadm trigger --subsystem-match=hidraw || true
fi
exit 0
EOF
chmod 755 "$pkg/DEBIAN/postinst"

mkdir -p "$root/dist"
output="$root/dist/inphic-mouse-linux-config_${version}_all.deb"
if dpkg-deb --help 2>/dev/null | grep -q root-owner-group; then
    dpkg-deb --root-owner-group --build "$pkg" "$output"
else
    dpkg-deb --build "$pkg" "$output"
fi
echo "Built $output"

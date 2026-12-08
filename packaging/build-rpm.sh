#!/bin/bash
# Build an RPM. Requires rpmbuild (rpm-build on Fedora, rpm on openSUSE).
# The result is dist/inphic-mouse-linux-config-<version>-1.noarch.rpm

set -eu

root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
version=$(cat "$root/packaging/version")
if ! command -v rpmbuild >/dev/null 2>&1; then
    echo "rpmbuild is not installed. On Fedora: sudo dnf install rpm-build" >&2
    exit 1
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
staged="$work/staged"
bash "$root/install.sh" --stage "$staged"
tar -C "$staged" -czf "$work/payload.tar.gz" .

topdir="$work/rpmbuild"
mkdir -p "$topdir/SOURCES" "$topdir/SPECS" "$topdir/BUILD" "$topdir/RPMS" "$topdir/SRPMS"
cp "$work/payload.tar.gz" "$topdir/SOURCES/payload.tar.gz"

cat > "$topdir/SPECS/inphic-mouse-linux-config.spec" << EOF
Name: inphic-mouse-linux-config
Version: $version
Release: 1
Summary: Configure HS6219-family INPHIC mice on Linux
License: MIT
URL: https://github.com/helberadrian/inphic-mouse-linux-config
Source0: payload.tar.gz
BuildArch: noarch
Requires: python3 >= 3.10, python3-gobject, gtk3

%description
GTK window for lights, DPI, profiles, and sleep. One Save writes the
whole configuration. The mouse must use the HS6219 protocol.

%install
mkdir -p %{buildroot}
tar -C %{buildroot} -xzf %{SOURCE0}

%files
/usr/bin/inphic-mouse-linux-config
/usr/share/inphic-mouse-linux-config
/usr/share/applications/inphic-mouse-linux.desktop
/usr/lib/udev/rules.d/71-inphic-plugdev.rules

%post
if command -v udevadm >/dev/null 2>&1; then
    udevadm control --reload-rules || true
    udevadm trigger --subsystem-match=hidraw || true
fi
EOF

rpmbuild --define "_topdir $topdir" -bb "$topdir/SPECS/inphic-mouse-linux-config.spec"
mkdir -p "$root/dist"
cp "$topdir/RPMS/noarch/inphic-mouse-linux-config-${version}-1."*.rpm "$root/dist/"
echo "Built $root/dist/inphic-mouse-linux-config-${version}-1.noarch.rpm"

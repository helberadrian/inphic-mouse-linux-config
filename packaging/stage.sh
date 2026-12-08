#!/bin/bash
# Copy the app into a prefix layout: DEST/bin, DEST/share, DEST/lib/udev.
# --prefix is the path the desktop file will call after installation.

set -eu

dest=""
prefix=""
while [ $# -gt 0 ]; do
    case "$1" in
        --dest) dest=$2; shift 2 ;;
        --prefix) prefix=$2; shift 2 ;;
        *) echo "Unknown argument: $1" >&2; exit 1 ;;
    esac
done

if [ -z "$dest" ] || [ -z "$prefix" ]; then
    echo "Usage: stage.sh --dest DIR --prefix /usr" >&2
    exit 1
fi

root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
if [ ! -f "$root/configure-mouse" ] || [ ! -d "$root/open-inphic-driver/open_inphic" ]; then
    echo "The HID driver is missing. Clone with: git clone --recurse-submodules" >&2
    exit 1
fi

app="$dest/share/inphic-mouse-linux-config"
mkdir -p "$app/models" "$dest/bin" "$dest/share/applications" "$dest/lib/udev/rules.d"

cp "$root/configure-mouse" "$root/catalog.py" "$root/i18n.py" "$app/"
cp "$root/models/"*.json "$root/models/README.md" "$app/models/"
mkdir -p "$app/open-inphic-driver"
cp -a "$root/open-inphic-driver/open_inphic" "$app/open-inphic-driver/"
chmod 755 "$app/configure-mouse"

cat > "$dest/bin/inphic-mouse-linux-config" << EOF
#!/bin/sh
set -eu
app_dir=\$(CDPATH= cd -- "\$(dirname "\$0")/../share/inphic-mouse-linux-config" && pwd)
if ! python3 -c 'import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk' >/dev/null 2>&1; then
    echo "GTK for Python is not installed." >&2
    echo "Install it with:" >&2
    echo "  curl -fsSL https://raw.githubusercontent.com/helberadrian/inphic-mouse-linux-config/main/install.sh | bash" >&2
    exit 1
fi
exec python3 "\$app_dir/configure-mouse" "\$@"
EOF
chmod 755 "$dest/bin/inphic-mouse-linux-config"

# Drop Path= / relative Exec= from the checkout desktop file; the install uses an absolute wrapper.
sed -e "s|^Exec=.*|Exec=$prefix/bin/inphic-mouse-linux-config|" \
    -e '/^Path=/d' \
    -e '/^TryExec=/d' \
    "$root/inphic-mouse-linux.desktop.in" > "$dest/share/applications/inphic-mouse-linux.desktop"
cp "$root/packaging/71-inphic-plugdev.rules" "$dest/lib/udev/rules.d/71-inphic-plugdev.rules"

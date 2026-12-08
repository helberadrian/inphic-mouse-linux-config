#!/bin/bash
# Install INPHIC Mouse Linux Config and the GTK / udev packages it needs.
#
# From a checkout:
#   ./install.sh
# From the web:
#   curl -fsSL https://raw.githubusercontent.com/helberadrian/inphic-mouse-linux-config/main/install.sh | bash

set -eu

repo_url="https://github.com/helberadrian/inphic-mouse-linux-config.git"
system=0
stage_only=""

while [ $# -gt 0 ]; do
    case "$1" in
        --system) system=1; shift ;;
        --stage) stage_only=$2; shift 2 ;;
        -h|--help)
            echo "Usage: install.sh [--system] [--stage DIR]"
            echo "  default   install for the current user, plus the system udev rule"
            echo "  --system  install under /usr"
            echo "  --stage   only fill a directory; used by the package builds"
            exit 0
            ;;
        *) echo "Unknown argument: $1" >&2; exit 1 ;;
    esac
done

script_path=${BASH_SOURCE[0]:-}
if [ -z "$script_path" ] || [ ! -f "$script_path" ]; then
    if ! command -v git >/dev/null 2>&1; then
        echo "git is required to download the application." >&2
        exit 1
    fi
    checkout=$(mktemp -d)
    trap 'rm -rf "$checkout"' EXIT
    git clone --depth 1 "$repo_url" "$checkout/src"
    git -C "$checkout/src" submodule update --init --depth 1
    exec bash "$checkout/src/install.sh" ${system:+--system} ${stage_only:+--stage "$stage_only"}
fi

root=$(CDPATH= cd -- "$(dirname "$script_path")" && pwd)

bash "$root/packaging/bind-dev-desktop.sh"

if [ -n "$stage_only" ]; then
    bash "$root/packaging/stage.sh" --dest "$stage_only" --prefix /usr
    exit 0
fi

as_root() {
    if [ "$(id -u)" -eq 0 ]; then
        "$@"
    elif command -v sudo >/dev/null 2>&1; then
        sudo "$@"
    elif command -v pkexec >/dev/null 2>&1; then
        pkexec "$@"
    else
        echo "Root is required to install packages and the udev rule." >&2
        exit 1
    fi
}

if [ -r /etc/os-release ]; then
    # shellcheck disable=SC1091
    . /etc/os-release
fi
family=${ID_LIKE:-${ID:-unknown}}

install_packages() {
    case " $family $ID " in
        *"debian"*|*"ubuntu"*|*"mint"*|*" pop "*|*" linuxmint "*)
            as_root apt-get update
            as_root apt-get install -y python3 python3-gi gir1.2-gtk-3.0 fonts-noto-cjk git ca-certificates
            ;;
        *"fedora"*|*"rhel"*|*"centos"*|*"rocky"*|*"almalinux"*)
            as_root dnf install -y python3 python3-gobject gtk3 google-noto-sans-cjk-fonts git ca-certificates
            ;;
        *"suse"*|*"opensuse"*)
            as_root zypper --non-interactive install python3 python3-gobject gtk3 noto-sans-cjk-fonts git ca-certificates
            ;;
        *"arch"*|*"manjaro"*)
            as_root pacman -S --needed --noconfirm python python-gobject gtk3 noto-fonts-cjk git ca-certificates
            ;;
        *)
            echo "Install Python 3.10 or newer, PyGObject, and GTK 3, then run this script again." >&2
            echo "Detected: ID=${ID:-unknown} ID_LIKE=${ID_LIKE:-}" >&2
            exit 1
            ;;
    esac
}

install_packages

if [ ! -d "$root/open-inphic-driver/open_inphic" ]; then
    git -C "$root" submodule update --init --depth 1
fi

if [ "$system" -eq 1 ]; then
    prefix=/usr
else
    prefix=$HOME/.local
fi
dest=$(mktemp -d)
trap 'rm -rf "$dest"' EXIT
bash "$root/packaging/stage.sh" --dest "$dest" --prefix "$prefix"

if [ "$system" -eq 1 ]; then
    as_root mkdir -p /usr/bin /usr/share/applications /usr/lib/udev/rules.d /usr/share/inphic-mouse-linux-config
    as_root cp -a "$dest/bin/inphic-mouse-linux-config" /usr/bin/
    as_root cp -a "$dest/share/inphic-mouse-linux-config/." /usr/share/inphic-mouse-linux-config/
    as_root cp "$dest/share/applications/inphic-mouse-linux.desktop" /usr/share/applications/
    as_root cp "$dest/lib/udev/rules.d/71-inphic-plugdev.rules" /usr/lib/udev/rules.d/
else
    mkdir -p "$prefix/bin" "$prefix/share/applications" "$prefix/share/inphic-mouse-linux-config"
    cp -a "$dest/bin/inphic-mouse-linux-config" "$prefix/bin/"
    cp -a "$dest/share/inphic-mouse-linux-config/." "$prefix/share/inphic-mouse-linux-config/"
    cp "$dest/share/applications/inphic-mouse-linux.desktop" "$prefix/share/applications/"
    as_root cp "$dest/lib/udev/rules.d/71-inphic-plugdev.rules" /etc/udev/rules.d/71-inphic-plugdev.rules
fi

if command -v udevadm >/dev/null 2>&1; then
    as_root udevadm control --reload-rules || true
    as_root udevadm trigger --subsystem-match=hidraw || true
fi

user_name=$(id -un)
if getent group plugdev >/dev/null 2>&1 && ! id -nG "$user_name" | grep -qw plugdev; then
    as_root usermod -aG plugdev "$user_name" || true
    echo "Added $user_name to plugdev. Log out and back in, then replug the receiver."
else
    echo "Replug the receiver so the access rule applies."
fi

if [ -n "${XDG_DATA_HOME:-}" ] || [ -d "$HOME/.local/share/applications" ]; then
    update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
fi
command -v update-desktop-database >/dev/null 2>&1 && \
    as_root update-desktop-database /usr/share/applications 2>/dev/null || true

echo "Installed: $prefix/bin/inphic-mouse-linux-config"
echo "Open INPHIC Mouse Linux Config from the application menu."

# INPHIC Mouse Linux Config

A GTK 3 window for configuring INPHIC mice that speak the HS6219 protocol. It sets the RGB effect, DPI levels, four profiles, report rate, and sleep timers from Linux. The pointer keeps working through the kernel's normal HID driver. This program only opens the configuration interface.

The window is **INPHIC Mouse Linux Config**. Labels are Spanish, English, Portuguese, Mandarin, Cantonese, or Japanese, and the choice is remembered. Chinese and Japanese need a CJK font; the installer adds Noto CJK. Click a model on the first screen. The app reads the connected mouse and continues only when the firmware id matches. One **Save** writes the whole configuration, after checking the connection again. A failed check shows a warning and does not write.

Settings are stored over **2.4G** or the **USB cable**. Bluetooth can see the mouse, but it cannot store lights, DPI, or the report rate. Do not flash firmware from this project.

The HID conversation is provided by [open-inphic-driver](https://github.com/BruceZhang1993/open-inphic-driver) (MIT). `CONFIGURATION.md` lists the same changes as terminal commands.

## Linux systems

The app needs a graphical session and three usual pieces:

- Python 3.10 or newer
- GTK 3 with PyGObject (`python3-gi` and the GTK 3 introspection package)
- `udev`, so the configuration hidraw node is writable by the logged-in user

It was developed and used on Linux Mint with Cinnamon, on X11. The same stack is what Ubuntu, Debian, Pop!_OS, Fedora, and Arch ship. Other desktop environments can run it because the window uses the system title bar rather than a custom GTK header bar. Both X11 and Wayland are fine as long as GTK can open a display.

It is not a kernel module. `usbhid` still moves the cursor. Root is not required after the udev rule below is installed. Distributions without the `plugdev` group still work: the rule also sets the `uaccess` tag, which `systemd-logind` uses to grant the active seat.

## Supported models

Only mice whose firmware id is in the HS6219 / YU family table below. The mouse reports that id on command `0x61`. Other INPHIC products use other protocols (for example Sinowealth `258a`, or devices on vendor id `248a`) and will not work here, even if the brand on the shell is the same.

The Linux window was exercised on the **INPHIC YC-CYBER** (元创.赛博, FWID `0x00710139`) through an HS6219 receiver (`32c2:0027`, receiver FWID `0x01660004`). The other rows are the models this protocol accepts. They show up in the model list. A file in `models/` can give one of them a clearer name; see `models/README.md`.

| FWID | Model |
| --- | --- |
| `0x00710102` | A1 |
| `0x00710107` | A9 |
| `0x00710252` | A9 二代 |
| `0x00710469` | A11 V2 |
| `0x00710170` | DR01 |
| `0x00710116` | DR5 |
| `0x00710171` | DR6 |
| `0x00710354` | DR6 PRO |
| `0x00710185` | DR8 |
| `0x00710223` | F8 |
| `0x00710101` | F9 |
| `0x00710343` | F9歼20主题版 |
| `0x00710305` | IN6 V3 |
| `0x00710407` | IN6 V4 |
| `0x00710289` | IN6 PRO |
| `0x00710288` | IN7 |
| `0x00710372` | IN7 PRO |
| `0x00710004` | IN10 |
| `0x00710100` | INX SE |
| `0x00710207`, `0x00710208` | M1 |
| `0x00710183` | M1 二代 |
| `0x00710184` | M1 PRO |
| `0x00710433` | M1 PRO V3 |
| `0x00710413`, `0x00710414` | M1 PRO V4 |
| `0x00710221` | M2 |
| `0x00710182` | M8 |
| `0x00710222` | M9 |
| `0x00710189` | X2 |
| `0x00710106` | X9 |
| `0x00710390` | YUN陨 |
| `0x00710036` | 元创.疾蜂 |
| `0x00710068` | 元创.星遂 |
| `0x00710139` | 元创.赛博 (INPHIC YC-CYBER) |
| `0x00710150` | 元创.可鲁 |
| `0x00710462` | 元创.可鲁 V3 |

The matching receivers are the BYKC 6239 dongle (`0x01660003`) and the BYKC 6219 dongle (`0x01660004`). They are not mice. The FWID `0x00710004` named IN10 in this table is this protocol. An IN10 identified by another tool under USB id `1d57:fa65` is a different device.

## What the window edits

- **Lights.** One effect shared by the front and the rear. Effects are off, blink, breathing, neon, steady color, rainbow, light chase, and stars. Brightness and speed each have four steps. Direction is forward or reverse.
- **DPI.** Up to eight slots. On the YC-CYBER the sensor steps seen in use are 800, 1600, 2400, 3200, 4800, and 12800. A slot can be turned off so the DPI button skips it. At least one slot must stay on.
- **Profiles.** Four profiles. Each stores the active DPI slot, the 2.4G rate, and the USB rate. Rates are 125, 250, 500, and 1000 Hz.
- **Sleep.** A short timer turns the RGB lights off. A longer timer enters deep sleep. Lift-off height is 1–4 mm. Ultra-low-power mode locks the report rate at 125 Hz. Bluetooth sleep codes can be stored from 2.4G or USB, but they apply only while the mouse is on Bluetooth.

The app does not remap buttons, edit macros, or write per-slot DPI colors. Those areas are a different part of the device memory.

## Battery lights

The three small charge LEDs are not the RGB channel. RGB is command `0x60`. Charge state is command `0x20`, and the app shows that reading unchanged.

On a 2.4G receiver the input report starts with the HID report id `0x0E`. The bytes that matter are:

| Byte | Mask | Meaning |
| --- | --- | --- |
| 8 | `0x7F` | Battery percent, 0–100 |
| 8 | `0x80` | Set while charging |
| 9 | `0x80` | Set while the mouse is online |

A YC-CYBER at the charge shown by the device answers `0x19` in byte 8, which is **25%** and not charging, with byte 9 `0x89` (online). The same byte is `0x64` on an X9 reporting 100%. Repeated reads of this mouse returned the same packet, and no other byte in the `0x20` report held a value in the 50–75 range. The percent is not derived from how many LEDs are lit.

INPHIC manuals for nearby models (IN9 / A9, not a YC-CYBER-specific sheet) describe the three LEDs as coarse bands:

| LEDs | Manual band |
| --- | --- |
| 3 steady | above 75% |
| 2 steady | about 50–75% |
| 1 steady | about 25–50% |
| 1 flashing | below 25% |

On the YC-CYBER those two indicators disagree. With two LEDs lit, the HID percent stays at 25. That split is in the mouse firmware: the LED pattern and byte 8 are not the same measurement. This app keeps the protocol percent. It does not invent a higher number to match the LEDs.

## Install

One command installs Python, GTK, the application, the menu entry, and the receiver access rule. It asks for your password when a system package or the udev rule is installed.

```bash
curl -fsSL https://raw.githubusercontent.com/helberadrian/inphic-mouse-linux-config/main/install.sh | bash
```

Then replug the receiver. On Debian, Ubuntu, and Linux Mint, log out and back in if the script added you to the `plugdev` group. The menu entry is **INPHIC Mouse Linux Config**. From a terminal:

```bash
~/.local/bin/inphic-mouse-linux-config
```

`./install.sh --system` installs the same files under `/usr` instead of your home directory.

### Packages

From a clone that includes the `open-inphic-driver` submodule:

```bash
packaging/build-deb.sh       # dist/*.deb   Debian, Ubuntu, Linux Mint
packaging/build-rpm.sh       # dist/*.rpm   Fedora and other RPM systems
packaging/build-appimage.sh  # dist/*.AppImage
```

The `.deb` and `.rpm` depend on the distribution's Python and GTK packages, so the mouse stack stays the one the system updates. The AppImage carries this application and still uses that system Python and GTK. Install those once with the curl command above, then the AppImage runs on its own.

The udev rule is `packaging/71-inphic-plugdev.rules`. The two-line split is required. `udev` only applies `IMPORT` to later rules, and a parent match such as `ATTRS{idVendor}` must stay on the same parent device. Putting the interface number in the same rule as the import does not match.

```
SUBSYSTEM=="hidraw", ATTRS{idVendor}=="32c2", ATTRS{idProduct}=="0027", IMPORT{builtin}="usb_id"
SUBSYSTEM=="hidraw", ATTRS{idVendor}=="32c2", ATTRS{idProduct}=="0027", ENV{ID_USB_INTERFACE_NUM}=="02", GROUP="plugdev", MODE="0660", TAG+="uaccess"
SUBSYSTEM=="hidraw", ATTRS{idVendor}=="32c2", ATTRS{idProduct}=="0024", IMPORT{builtin}="usb_id"
SUBSYSTEM=="hidraw", ATTRS{idVendor}=="32c2", ATTRS{idProduct}=="0024", ENV{ID_USB_INTERFACE_NUM}=="02", GROUP="plugdev", MODE="0660", TAG+="uaccess"
SUBSYSTEM=="hidraw", ATTRS{idVendor}=="32c2", ATTRS{idProduct}=="001b", GROUP="plugdev", MODE="0660", TAG+="uaccess"
```

`32c2:0027` is the HS6219 receiver, `32c2:0024` is the wired mouse, and `32c2:001b` is the bootloader. Only interface 02 of the first two is the configuration channel (HID usage page `0xFF0F`, usage `0x01`, report id `0x0E`). The pointer interfaces stay restricted. On Debian, Ubuntu, and Linux Mint the user also needs to be in `plugdev`.

To run from a checkout instead of an install:

```bash
git clone --recurse-submodules https://github.com/helberadrian/inphic-mouse-linux-config.git
cd inphic-mouse-linux-config
./packaging/bind-dev-desktop.sh   # once per clone: double-click launcher in the project folder
python3 configure-mouse
```

Cinnamon and Nemo require an absolute `Exec=` path in a `.desktop` file that lives inside the checkout. `bind-dev-desktop.sh` writes `inphic-mouse-linux.desktop` from `inphic-mouse-linux.desktop.in` and marks it as trusted. `./install.sh` runs the same step automatically.

```bash
python3 run-tests
```

`run-tests --hardware` reads the connected mouse and writes that same configuration back. It needs a display.

## Development and branches

Day-to-day work lands on **`develop`**. **`main`** is the stable branch installers and `raw.githubusercontent.com` links use (for example the curl command in [Install](#install)). Release work merges **`develop` → `main`** through a pull request on GitHub, not by pushing straight to `main`.

| Branch | Role |
| --- | --- |
| `develop` | Integration branch for changes under test |
| `main` | Stable branch; matches what end users install from this repo |

### Maintainer workflow

```bash
git clone --recurse-submodules https://github.com/helberadrian/inphic-mouse-linux-config.git
cd inphic-mouse-linux-config
git checkout develop
git pull origin develop
# edit, commit
git push origin develop
```

When `develop` is ready to ship, open a pull request from `develop` into `main`, review the diff, approve it, and merge. Do not enable **auto-merge** on that pull request; merge manually after review.

With [GitHub CLI](https://cli.github.com/) already authenticated:

```bash
gh pr create --base main --head develop --title "Release: …" --body "…"
```

### Contributions from others

Fork the repository, create a branch from **`develop`**, push your branch, and open a pull request **into `develop`**. External contributors cannot merge their own pull requests; a maintainer reviews and merges.

Pull requests targeting **`main`** require **at least one approving review** before GitHub allows a merge. Pushes to `main` are blocked by branch protection except for repository administrators who choose to bypass it in an emergency.

### Tests before you push

```bash
python3 run-tests
```

Use `run-tests --hardware` only when a supported mouse is connected over 2.4G or USB and a display is available.

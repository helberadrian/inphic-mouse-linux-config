# Agent context

INPHIC Mouse Linux Config is a GTK 3 window for HS6219-family mice on Linux. It depends on the cloned `open-inphic-driver` (MIT). Do not rewrite that driver unless a bug in this app requires it. Do not vendor the Windows installer, `.exe` files, or firmware.

## Layout

- `configure-mouse` launches the window. `run-tests` runs the suite. `run-tests --hardware` reads the real mouse and writes the same configuration back.
- `i18n.py` holds every interface string: `es`, `en`, `pt`, `zh` (Mandarin, simplified), `yue` (Cantonese), and `ja`. Add a language there instead of hardcoding labels. The language combo must use `i18n.choices()`.
- `catalog.py` and `models/*.json` build the model list. A contributed JSON overrides the generic FWID entry and is listed first.
- `CONFIGURATION.md` is the terminal command reference. `README.md` is the public setup guide.

## Behavior that must stay

- One **Save** writes the whole draft. There is no per-tab save.
- On open, and again before save, read the mouse. If that read fails, show a warning and do not write.
- The first screen is the model list. One click checks the connected mouse. If the FWID does not match, show the warning and stay on the list. Do not open the settings screen.
- The settings screen shows the chosen model name. The window uses the system title bar. Do not add a custom header bar: on Cinnamon it breaks minimize, maximize, and resize.
- The language choice is saved under `~/.config/inphic-mouse-linux/language`. Rebuilding the windows is how a language change is applied.
- Battery percent is the value the mouse reports (`report[8] & 0x7F` on command `0x20`). Do not rescale it to match the battery LEDs.
- Bluetooth cannot store settings. Connect over 2.4G or USB. Do not flash firmware.
- This protocol is the HS6219 / YU family in `open_inphic.hid.MODELS`. Other INPHIC USB IDs are different protocols. Do not add them as if they shared this code.
- Button remapping, macros, and per-slot DPI colors are not written.

## Permissions

The working udev rule is in `README.md`. `IMPORT{builtin}="usb_id"` and `ENV{ID_USB_INTERFACE_NUM}=="02"` must be two separate rules. Combined parent matches do not see the imported variable. Only interface 02 of `32c2:0027` and `32c2:0024` is the configuration hidraw. Do not loosen the pointer interfaces.

## Tests

GTK needs a display. `App(load=False)` must not touch hardware. Load `configure-mouse` with `SourceFileLoader` and insert the module into `sys.modules` before `exec_module`. Keep the default test language `es`. A simulated test must not require the real mouse.

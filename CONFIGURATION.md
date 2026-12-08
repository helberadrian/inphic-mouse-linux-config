# INPHIC Mouse Linux Config

Open the `configure-mouse` window. It is in the application menu as **INPHIC Mouse Linux Config**, or from a terminal in this repository:

```bash
python3 configure-mouse
```

Set the mouse to **2.4G** or connect the USB cable. On the first screen, pick the language and click the model. If the connected mouse is a different model, the app shows a warning and stays on the list. When the model matches, the next screen names the model being configured, checks the connection and shows the current settings. Change the tabs and press **Save** once. Save checks the connection again and, if that fails, warns without writing. Another model of this series is added with a file in `models/`.

[open-inphic-driver](https://github.com/BruceZhang1993/open-inphic-driver) is what talks to the receiver. The window uses it internally. The commands below are for the terminal. The Windows program and Wine are not required: the kernel already moves the pointer.

The mouse this was written for is the **元创.赛博** (`FWID 0x00710139`), on an **HS6219** receiver (`32c2:0027`, firmware `V0166.0004.0902`).

## Before changing anything

1. Set the mouse switch to **2.4G** or connect the **USB cable**. Bluetooth can show the device, but it does not save lights, DPI or the report rate.
2. If the mouse is asleep, move it or click before running a command.
3. Install the access rule from `README.md` as `/etc/udev/rules.d/71-inphic-plugdev.rules` and add your user to `plugdev`. `sudo` is not required after that. If a command cannot open `/dev/hidrawN`, unplug the receiver and plug it back in.

From `open-inphic-driver`:

```bash
cd open-inphic-driver
alias inphic='python3 inphic.py --connection 2.4g'
```

For the cable, change `2.4g` to `usb`.

## Read the current configuration

```bash
inphic status
```

This prints the model, firmware, battery, mode, DPI, report rate, light, sleep and advanced options. `inphic firmware` prints only the versions.

## Lights

The front and the rear share one effect. Each zone cannot be painted separately.

```bash
inphic set-led --effect 4 --brightness 3 --speed 2
```

| `--effect` | What it does |
| --- | --- |
| 1 | Off |
| 2 | Blink |
| 3 | Breathing |
| 4 | Neon |
| 5 | Steady color |
| 6 | Rainbow |
| 7 | Light chase |
| 8 | Stars |

- `--brightness` and `--speed` go from `0` to `3`.
- `--direction` is `forward` or `reverse`.
- Effect `0` exists in the protocol. Use `1` to turn the lights off.

Slow breathing at low brightness:

```bash
inphic set-led --effect 3 --brightness 1 --speed 0 --direction forward
```

If the mouse stays still, it sleeps and the lights turn off until it moves. That is the sleep timer below, not the effect.

## DPI

Values accepted by this mouse: 800, 1600, 2400, 3200, 4800 and 12800. Six levels are active (1 to 6). Levels 7 and 8 are disabled.

```bash
inphic set-slot 3          # make level 3 active
inphic set-dpi 2400 --slot 3
inphic disable-slot 6      # hide a level from the DPI button cycle
```

To use a disabled level again, assign a DPI:

```bash
inphic set-dpi 12800 --slot 6
```

## Report rate

Allowed values: `125`, `250`, `500` and `1000` Hz. There are four profiles (`--mode 1` to `4`). Without `--mode`, the command changes the profile currently in use.

```bash
inphic set-rate 1000             # 2.4G receiver, current profile
inphic set-usb-rate 1000 --mode 1
inphic set-mode 2                # switch profile
```

## Sleep and advanced options

```bash
inphic set-advance --sleep 2 --deep-sleep 1 --lift 1
```

`--sleep` is the short sleep, in seconds:

| Code | Time |
| --- | --- |
| 0 | 10 s |
| 1 | 30 s |
| 2 | 60 s |
| 3 | 2 min |
| 4 | 3 min |
| 5 | 5 min |
| 6 | 10 min |

`--deep-sleep` is deep sleep, in minutes: 5, 10, 15, 20, 30, 40 or 60, using codes `0` to `6` in that order.

`--lift` is the height where the sensor stops tracking: `0` = 1 mm, `1` = 2 mm, `2` = 3 mm, `3` = 4 mm.

Switches, each `on` or `off`:

```bash
inphic set-advance --ripple-control on --line-correct off --move-wake-up on
```

- `--ultra-low-delay`: less latency while drawing lines.
- `--ultra-low-power`: saves battery and **locks the report rate at 125 Hz** while it is on.
- `--ripple-control`: smooths jitter at high speed.
- `--move-wake-up`: wake the mouse when it moves.
- `--line-correct`: makes straight lines easier.
- `--bluetooth-sleep` and `--bluetooth-deep-sleep`: Bluetooth sleep codes `0` to `7`. They are written over 2.4G or the cable.

## What this tool does not do

It does not remap buttons or edit macros. Those areas live in another part of the mouse memory, and this project does not write them on purpose.

Do not update the firmware unless you know why. `inphic upgrade` erases and rewrites the internal program, works only over the cable, and can leave the mouse unusable if it is interrupted.

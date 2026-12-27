<div align="center">

# simpleTimer

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) &nbsp; ![Windows](https://img.shields.io/badge/Windows-0078D6?style=flat-square&logo=windows&logoColor=white)

**A lightweight cyclic timer for Windows that lives in the system tray and alternates between two intervals.**  
*No attention required — it just reminds you, uses almost no resources, and stays out of your way.*

</div>

## ⚡️ Why does this exist?

I needed something that was simple:

- sits quietly in the tray,
- alternates two intervals (e.g. 20 min work / 50 min pause),
- plays a custom sound I control

It's also a possible building block for a future project of mine with similar functionality.

The icon is taken from [here](https://fontawesome.com/icons/classic/solid/bell).

The sound effects were created by me personally.

## ⚙️ Features

- Alternates two intervals: **A** and **B** (default: 60 seconds each)
- Plays a sound at the end of each interval:
  - `beep_a.wav` for mode A,
  - `beep_b.wav` for mode B.
- If sound files are missing — falls back to a system beep (`winsound.Beep`)
- Lives in the system tray, shows status, allows resetting the cycle and testing sounds
- Writes a log to `simpleTimer.log` next to the `.exe`
- Config file `simpleTimer.ini` is created automatically

## 📋 Files

| File | Purpose |
|---|---|
| `simpleTimer.ini` | Interval settings (auto-created) |
| `beep_a.wav` | Sound for mode A (optional) |
| `beep_b.wav` | Sound for mode B (optional) |
| `icon.ico` | Tray icon (optional, recolored in code) |
| `simpleTimer.log` | Runtime log (auto-created) |

## 🛠 How to run

1. Download [`.zip`](https://github.com/Shikei4/simple-timer/releases/download/1.0/simple-timer.zip)
2. Put it in any folder and run .exe
3. Add to startup (via `shell:startup` or registry)

## 🦾 Author

Developed in 2026 for personal use.

* Author: Sh!kei
* License: GNU General Public License v3.0.

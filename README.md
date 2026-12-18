# Minesweeper Prototype

An original recreation in the spirit of the 1990 Windows 3.x prototype
Minesweeper (Curt Johnson / Robert Donner era, Entertainment Pack 1990,
built into Windows 3.1 in 1992). Gray beveled tiles, red LED counters,
smiley reset button, classic number colors.

**Asset originality:** no Microsoft sprites or sounds are used or copied.
Every PNG in `assets/` was drawn from scratch with PIL and every WAV
synthesized from math (see `generate_assets.py`, rerun it anytime —
needs `pip install pillow`; the game itself does not).

## Run it

Pure Python 3 standard library (tkinter). No installs needed to play.

### Ubuntu
```bash
cd minesweeper-prototype
python3 minesweeper.py
```
If tkinter is missing: `sudo apt install python3-tk`
Sound uses `paplay`/`aplay` if present; silent otherwise.

### Windows 11
Install Python from python.org (tkinter is included), then:
```bat
cd minesweeper-prototype
py minesweeper.py
```
Sound uses the built-in `winsound`.

## How to play
- **Left-click** reveal (first click is never a mine)
- **Right-click** flag → ? → clear
- **Both buttons** on a number: chord (reveal neighbors if flags match)
- **Smiley / F2 / Game → New**: new game
- **Game menu**: Beginner 9×9/10, Intermediate 16×16/40, Expert 30×16/99
- Timer starts on first reveal, caps at 999. Mine counter goes negative
  if you over-flag, like the original.

## Cheat codes (classic, working)
1. **xyzzy mine detector** — type `xyzzy`, then press **Shift+Enter**.
   A pixel at the top-left corner of the game window turns **white over
   a safe square, black over a mine** as you move the mouse.
   (In the original it was the top-left pixel of the whole screen;
   here it's the window corner so it works on modern desktops.)
2. **Stop the timer** — hold **both mouse buttons** down and press
   **Esc**. Timer freezes; take all the time you want.

## Build a Windows .exe
Built Dec 17, 2026 on Jordan's laptop (Python 3.12 + PyInstaller),
`Minesweeper.exe` on his Desktop, rebuilt with the win ending
(10,464,095 bytes, Dec 17 9:49 PM CT). To rebuild:
```bat
py -m pip install pyinstaller
py -m PyInstaller --onefile --windowed --add-data "assets;assets" minesweeper.py
```
Result: `dist\minesweeper.exe`. Note: when frozen, the game looks for
`assets` next to the script path; if sounds don't play in the .exe,
copy the `assets` folder next to `minesweeper.exe` — the game itself
draws everything programmatically and plays fine without them.

## Packaging: Flatpak, Windows .exe, Android APK
Status Dec 17, 2026: the Muse VM has no flatpak-builder, Wine, Java,
or Android SDK, so **none of the three binaries was built there** —
all scaffolding below is ready to build on a machine with the tools.

### Flatpak (scaffold ready, bundle not built)
`packaging/flatpak/` has the manifest
(`org.jordan.MinesweeperPrototype.yml`, freedesktop 24.08 runtime),
desktop file, metainfo, and 512px icon. On Ubuntu:
```bash
sudo apt install flatpak flatpak-builder
./packaging/flatpak/build-flatpak.sh   # produces minesweeper-prototype.flatpak
flatpak install --user minesweeper-prototype.flatpak
```
Note: the game needs Python tkinter inside the runtime — verify on
first build; if the runtime lacks it, a tcl/tk module must be added
to the manifest.

### Windows .exe (built on Jordan's laptop Dec 17, 2026)
- Local: `packaging\windows\build-windows.bat` from the project root
  on Windows 11 → `dist\minesweeper.exe`.
- CI: `.github/workflows/build-windows-exe.yml` builds it on a
  GitHub Windows runner and uploads `minesweeper-exe` artifact
  (push this folder as a repo root, or run workflow_dispatch).

### Android APK (Kivy port written, APK not built here)
tkinter can't run on Android, so `android/` is a Kivy port sharing
the same Board logic, with touch cheats (triple-tap smiley = xyzzy
detector, triple-tap timer = freeze) and `buildozer.spec`.
Build steps in `android/README-android.md` (needs JDK 17 +
Android SDK/NDK; first buildozer run downloads them).

## Files
- `minesweeper.py` — the game (logic class `Board` is UI-free/testable)
- `generate_assets.py` — regenerates all PNG/WAV assets from scratch
- `assets/` — 18 PNGs (tiles, numbers 1–8, flag, mines, ? , 4 faces),
  4 WAVs (click, flag, win, explode)
- `tests/test_logic.py` — headless logic tests: `python3 tests/test_logic.py`

## Win ending (added Dec 17, 2026)
Winning now shows a celebration overlay: big sunglasses smiley,
"You win!", your time, and falling confetti (all drawn in code,
original). Click/tap to dismiss; smiley starts a new game. Present
in the desktop game (`minesweeper.py`, so the Flatpak build picks it
up automatically — manifest installs that file) and in the Kivy
Android port (`android/main.py` WinOverlay).

## iOS — possible, not built
No .ipa has been built. Two routes:
1. **Swift/SwiftUI rewrite + xtool** (no Mac needed): rewrite the
   game in SwiftUI (Board logic ports directly), build/sign/install
   from Linux with xtool. Needs: Swift toolchain, multi-GB Xcode.xip
   SDK download, a real iPhone over USB (no simulator off macOS),
   Developer Mode on the phone. Signing: free Apple ID = app stops
   opening after 7 days, reinstall with the cable; paid Apple
   Developer Program ($99/yr) = 1-year signing + TestFlight.
   Jordan enters his own Apple ID + 2FA himself; never in chat.
2. **Kivy iOS toolchain** (kivy-ios): reuses `android/main.py`, but
   still needs a Mac/Xcode to compile and sign — no good here.

Route 1 is the plan if Jordan wants it; it's a rewrite, not a
repackage, so it needs his go-ahead and an iPhone in hand to test.

---
Made by Muse (Meta AI) for Jordan.

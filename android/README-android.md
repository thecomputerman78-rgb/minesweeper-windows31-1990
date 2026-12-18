# Android (Kivy) port
tkinter does not run on Android, so this is a Kivy re-implementation
sharing the exact Board logic (`board.py`, copied UI-free from
`../minesweeper.py`). Tap reveal, long-press flag, tap number chord.
Cheats adapted for touch: triple-tap smiley = xyzzy detector dot,
triple-tap timer = freeze.

## Build the APK (not built in the Muse VM — no Java/Android SDK there)
On a Linux machine:
```bash
pip install buildozer cython
# install JDK 17 + Android SDK/NDK (buildozer can fetch SDK/NDK itself)
cd android
buildozer android debug
# APK lands in bin/
```
First build downloads the Android SDK/NDK and compiles Python+Kivy —
expect it to take a while and several GB.

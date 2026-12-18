@echo off
REM Build minesweeper.exe on Windows 11. Run from the project root.
py -m pip install --upgrade pyinstaller
py -m PyInstaller --onefile --windowed --name minesweeper --add-data "assets;assets" minesweeper.py
echo Built dist\minesweeper.exe

@echo off
cd /d "%~dp0"
py -m pip install pillow opencv-python pyinstaller
py -m PyInstaller --onefile --noconsole --name RefOverlay ref_overlay.py
pause

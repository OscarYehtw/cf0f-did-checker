@echo off
REM Build the cf0f_did_checker.py into an executable using PyInstaller

REM Check if icon exists
if not exist cie256x256.ico (
    echo ERROR: Icon file cie256x256.ico not found!
    pause
    exit /b
)

REM Ensure pyinstaller is installed
pip install pyinstaller

REM Remove previous build/dist folders
rmdir /s /q build
rmdir /s /q dist
rmdir /s /q __pycache__
del /q cf0f_did_checker.spec

REM Build the executable with GUI window (no console)
pyinstaller ^
  --noconsole ^
  --onefile ^
  --icon=cie256x256.ico ^
  --add-data "cie256x256.ico;." ^
  --additional-hooks-dir=. ^
  cf0f_did_checker.py

copy dist\cf0f_did_checker.exe .

echo Build complete.

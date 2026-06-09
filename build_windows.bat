@echo off
REM Build Godot AI Game Builder as a single Windows .exe
REM Requires Python 3.10+ and pip installed.

echo Installing dependencies...
pip install -r requirements.txt pyinstaller

echo Building .exe...
pyinstaller --noconfirm --onefile --windowed ^
    --name "GodotAIBuilder" ^
    --icon "godotai\resources\icon.ico" ^
    --add-data "godotai;godotai" ^
    main.py

echo.
echo Done! Find the .exe at:  dist\GodotAIBuilder.exe
pause

@echo off
rem 🪟 ShortAction — compilation d'un .exe Windows avec PyInstaller.
rem Usage : scripts\compiler-windows.bat
cd /d "%~dp0.."

py -m pip install --upgrade pyinstaller >nul 2>&1
py -m pip install -r requirements.txt -r requirements-windows.txt >nul 2>&1

py -m PyInstaller ^
    --name ShortAction ^
    --windowed ^
    --noconfirm ^
    --paths src ^
    --add-data "translations;translations" ^
    main.py

echo.
echo Compilation terminee : dist\ShortAction.exe
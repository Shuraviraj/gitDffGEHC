@echo off
echo Building GitLab MCP Server...
call venv\Scripts\activate.bat

:: Create output directory if it doesn't exist
if not exist "mcp-portable" mkdir mcp-portable

:: Run PyInstaller
:: --onefile: Bundles everything into a single .exe
:: --name: Name of the output executable
:: --distpath: Where to put the .exe
:: --noconfirm: Overwrite existing files
pyinstaller --onefile --name gitlab-mcp --distpath mcp-portable --noconfirm src/main.py

echo.
echo Build complete! The executable is in mcp-portable/gitlab-mcp.exe
echo Copying .env.example if it exists...
if exist ".env" copy ".env" "mcp-portable\.env.example"

echo.
pause

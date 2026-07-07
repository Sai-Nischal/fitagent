@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
set "NODE_PATH=%SCRIPT_DIR%.node-portable\node-v22.14.0-win-x64"
set "PATH=%NODE_PATH%;%PATH%"
"%NODE_PATH%\node.exe" %*

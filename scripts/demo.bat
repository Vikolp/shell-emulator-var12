@echo off
cd /d "%~dp0.."
call run.bat --vfs examples/deep --script scenarios/copy.txt
if errorlevel 1 exit /b 1
call run.bat --vfs examples/deep --script scenarios/vfs.txt

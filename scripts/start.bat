@echo off
cd /d "%~dp0.."
call run.bat --vfs scenarios --script scenarios/start.txt
call run.bat --script scenarios/start.txt

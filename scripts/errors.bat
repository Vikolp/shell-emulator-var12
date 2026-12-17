@echo off
cd /d "%~dp0.."
call run.bat --vfs scenarios --script scenarios/error.txt
call run.bat --script scenarios/missing.txt
call run.bat --vfs

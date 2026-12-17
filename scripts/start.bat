@echo off
cd /d "%~dp0.."
call run.bat --vfs scenarios --script scenarios/start.txt
call run.bat --script scenarios/start.txt
call run.bat --vfs examples/minimal --script scenarios/vfs.txt
call run.bat --vfs examples/files --script scenarios/vfs.txt
call run.bat --vfs examples/deep --script scenarios/vfs.txt

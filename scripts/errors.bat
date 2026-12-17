@echo off
cd /d "%~dp0.."
call run.bat --vfs scenarios --script scenarios/error.txt
call run.bat --script scenarios/missing.txt
call run.bat --vfs
call run.bat --vfs examples/minimal --script scenarios/vfs.txt
call run.bat --vfs examples/files --script scenarios/vfs.txt
call run.bat --vfs examples/deep --script scenarios/vfs.txt
call run.bat --vfs missing --script scenarios/start.txt
call run.bat --vfs README.md --script scenarios/start.txt
call run.bat --script scenarios/vfs-error.txt
call run.bat --vfs examples/deep --script scenarios/ls-error.txt
call run.bat --vfs examples/deep --script scenarios/cd-error.txt
call run.bat --vfs examples/deep --script scenarios/cal-error.txt
call run.bat --vfs examples/deep --script scenarios/mkdir-error.txt
call run.bat --vfs examples/deep --script scenarios/cp-error.txt
call run.bat --vfs examples/deep --script scenarios/recursive-error.txt

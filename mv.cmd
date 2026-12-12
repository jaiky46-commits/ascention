@echo off
rem Windows launcher for run.py: puts ffmpeg and the venv's fribidi.dll (needed
rem by Pillow for correct Tamil text shaping) on PATH, then forwards all args.
rem   mv check briefs\<slug>.json
rem   mv --config config_shorts.json all briefs\<slug>-short.json
setlocal
cd /d "%~dp0"
set "PATH=%~dp0.venv\Scripts;%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin;%PATH%"
set PYTHONUTF8=1
"%~dp0.venv\Scripts\python.exe" run.py %*

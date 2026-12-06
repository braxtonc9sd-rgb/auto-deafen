@echo off
cd /d "%~dp0"
title Auto Deafen
where py >/dev/null 2>/dev/null && (py auto_deafen.py) || (python auto_deafen.py)
pause

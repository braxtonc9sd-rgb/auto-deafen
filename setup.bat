@echo off
cd /d "%~dp0"
echo Installing Auto Deafen... this window will close when done. Log: setup_log.txt
call :main > setup_log.txt 2>&1
type setup_log.txt
timeout /t 10
exit /b
:main
echo === Auto Deafen setup %date% %time% ===
set PY=
where py
if not errorlevel 1 set PY=py
if not defined PY where python
if not defined PY if not errorlevel 1 set PY=python
if not defined PY (echo NO_PYTHON & exit /b 1)
echo Using %PY%
%PY% --version
%PY% -m pip install -r requirements.txt
if errorlevel 1 (echo PIP_FAILED & exit /b 1)
%PY% -c "import auto_deafen; auto_deafen.ensure_model()"
if errorlevel 1 (echo MODEL_FAILED & exit /b 1)
echo SETUP_OK
exit /b 0

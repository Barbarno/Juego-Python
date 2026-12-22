@echo off
cd /d "%~dp0"
set PY=py
where py >nul 2>nul || set PY=python
%PY% -m pip install -r requirements.txt || goto error
%PY% main.py || goto error
exit /b 0
:error
echo.
echo Algo ha fallado. Comprueba que Python esta instalado con "Add Python to PATH".
pause

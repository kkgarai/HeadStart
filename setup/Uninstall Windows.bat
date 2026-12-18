@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"
if not exist "%~dp0manifest.json" if exist "%~dp0..\manifest.json" cd /d "%~dp0.."
call :findpython
if not defined PYEXE (
  echo Python 3 was not found. Install it from python.org, then double-click this file again.
  echo The Microsoft Store Python alias opens a window and does not run this command.
  set "status=1"
  goto done
)
"!PYEXE!" !PYARGS! extension\skill\scripts\uninstall-native-host.py
set "status=!ERRORLEVEL!"
goto done

:findpython
set "PYEXE="
set "PYARGS="
if exist "%SystemRoot%\py.exe" (
  set "PYEXE=%SystemRoot%\py.exe"
  set "PYARGS=-3"
  goto :eof
)
if exist "%LocalAppData%\Programs\Python\Launcher\py.exe" (
  set "PYEXE=%LocalAppData%\Programs\Python\Launcher\py.exe"
  set "PYARGS=-3"
  goto :eof
)
for /d %%D in ("%LocalAppData%\Programs\Python\Python3*") do (
  if not defined PYEXE if exist "%%~D\python.exe" set "PYEXE=%%~D\python.exe"
)
if defined PYEXE goto :eof
for /d %%D in ("%ProgramFiles%\Python3*") do (
  if not defined PYEXE if exist "%%~D\python.exe" set "PYEXE=%%~D\python.exe"
)
if defined PYEXE goto :eof
for /f "delims=" %%P in ('where py 2^>nul') do (
  echo %%P | findstr /I /C:"\WindowsApps\" >nul
  if errorlevel 1 if not defined PYEXE (
    set "PYEXE=%%P"
    set "PYARGS=-3"
  )
)
if defined PYEXE goto :eof
for /f "delims=" %%P in ('where python 2^>nul') do (
  echo %%P | findstr /I /C:"\WindowsApps\" >nul
  if errorlevel 1 if not defined PYEXE set "PYEXE=%%P"
)
goto :eof

:done
echo.
if "%status%"=="0" (
  echo Host removed. Remove the extension in chrome://extensions.
) else (
  echo Uninstall did not finish. Read the message above.
)
pause
exit /b %status%

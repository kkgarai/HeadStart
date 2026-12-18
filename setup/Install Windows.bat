@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"
if exist "%~dp0manifest.json" if exist "%~dp0setup-headstart.py" (
  call :runpy "%~dp0setup-headstart.py"
  goto finish
)
if exist "%~dp0..\manifest.json" if exist "%~dp0setup-headstart.py" (
  call :runpy "%~dp0setup-headstart.py"
  goto finish
)
where git >nul 2>&1
if errorlevel 1 (
  echo Git is required.
  set "status=1"
  goto finish
)
set "branch=main"
set "repo=https://github.com/kkgarai/HeadStart.git"
set "dest=%USERPROFILE%\HeadStart"
if not exist "%dest%\.git" (
  git clone --branch %branch% --single-branch %repo% "%dest%"
  if errorlevel 1 (
    set "status=1"
    goto finish
  )
  goto runsetup
)
git -C "%dest%" remote get-url origin > "%TEMP%\headstart-origin.txt"
findstr /I /C:"kkgarai/HeadStart" "%TEMP%\headstart-origin.txt" >nul
if not errorlevel 1 git -C "%dest%" remote set-url origin %repo%
del "%TEMP%\headstart-origin.txt" >nul 2>&1
git -C "%dest%" config --get-all remote.origin.fetch | findstr /C:"refs/heads/%branch%:" >nul
if errorlevel 1 (
  git -C "%dest%" remote set-branches --add origin %branch%
  if errorlevel 1 (
    set "status=1"
    goto finish
  )
)
git -C "%dest%" fetch origin %branch%
if errorlevel 1 (
  set "status=1"
  goto finish
)
git -C "%dest%" checkout -B %branch% origin/%branch%
if errorlevel 1 (
  set "status=1"
  goto finish
)
git -C "%dest%" pull --ff-only origin %branch%
if errorlevel 1 (
  set "status=1"
  goto finish
)
:runsetup
set "HEADSTART_LAUNCHER_DIR=%~dp0"
call :runpy "%~dp0setup-headstart.py"
goto finish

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

:runpy
call :findpython
if not defined PYEXE (
  echo Python 3 was not found. Install it from python.org, then double-click this file again.
  echo The Microsoft Store Python alias opens a window and does not run this install.
  set "status=1"
  goto :eof
)
"!PYEXE!" !PYARGS! "%~1"
set "status=!ERRORLEVEL!"
goto :eof

:finish
echo.
if "%status%"=="0" (
  echo Install finished. Load unpacked the folder printed above, then click the toolbar icon.
) else (
  echo Install did not finish. Read the message above.
)
pause
exit /b %status%

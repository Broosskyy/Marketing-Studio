@echo off
rem Bringt neue Bilder, Filme und Berichte ins Portal. Ohne Angaben: alles, was neu ist. Hilfe: nexus-sync --hilfe
setlocal
set "HIER=%~dp0"
if defined NEXUS_PYTHON if exist "%NEXUS_PYTHON%" set "PY=%NEXUS_PYTHON%" & goto start
for /f "delims=" %%G in ('git -C "%HIER%." rev-parse --path-format^=absolute --git-common-dir 2^>nul') do set "HAUPT=%%G\.."
for %%P in ("%HIER%..\..\project-nexus\.pipeline\v313\Scripts\python.exe" "%HAUPT%\project-nexus\.pipeline\v313\Scripts\python.exe") do if exist "%%~P" set "PY=%%~P" & goto start
where py >nul 2>nul && set "PY=py" && goto start
echo Python fehlt. Entweder den Ordner .pipeline\v313 wiederherstellen oder NEXUS_PYTHON auf eine python.exe setzen.
exit /b 1
:start
"%PY%" -X utf8 "%HIER%nexus_sync.py" %*
exit /b %errorlevel%

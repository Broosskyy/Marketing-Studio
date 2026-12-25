@echo off
chcp 65001 >nul
node "%~dp0heimnetz.mjs" stopp
pause

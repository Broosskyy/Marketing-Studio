@echo off
chcp 65001 >nul
node "%~dp0heimnetz.mjs" start && call "%~dp0sync\nexus-sync.cmd" kopplung
pause

@echo off
rem Starts the locator without a console window (pythonw).
cd /d "%~dp0"
start "" pythonw locator.py

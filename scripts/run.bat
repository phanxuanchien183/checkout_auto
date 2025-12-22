@echo off
REM 활성화된 가상환경이 있다고 가정하고 실행
REM (없다면 먼저: python -m venv .venv && .venv\Scripts\activate)

cd /d %~dp0..
python -m src.main



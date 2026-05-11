@echo off
if not exist venv\Scripts\python.exe (
  echo Ambiente virtual nao encontrado. Execute setup.ps1 primeiro.
  exit /b 1
)
echo Iniciando servidor...
venv\Scripts\python.exe main.py\app.py

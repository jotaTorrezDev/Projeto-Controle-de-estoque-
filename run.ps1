if (-Not (Test-Path .\venv\Scripts\python.exe)) {
  Write-Error "Ambiente virtual não encontrado. Execute .\setup.ps1 primeiro."
  exit 1
}
Write-Host "Iniciando servidor..."
.\venv\Scripts\python.exe .\main.py\app.py

Write-Host "=== EstoqueQR Setup (Windows) ==="
python -m venv .\venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r .\requirements.txt
.\venv\Scripts\python.exe .\main.py\init_db.py

Write-Host ""
Write-Host "=== Pronto! ==="
Write-Host "Para iniciar o servidor, execute:"
Write-Host "  .\venv\Scripts\Activate.ps1"
Write-Host "  python .\main.py\app.py"
Write-Host ""
Write-Host "Abra no navegador: http://localhost:5000"
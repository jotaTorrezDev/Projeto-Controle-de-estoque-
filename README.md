# EstoqueQR

Projeto Flask para controle de estoque com QR Codes.

## Como rodar no Windows

1. Abra o PowerShell no diretório do projeto:
   `c:\Users\balck\OneDrive\Desktop\Projeto-jota`

2. Execute o script de setup:
   `.\setup.ps1`

3. Inicie o servidor:
   `.\run.ps1`

4. Acesse no navegador:
   `http://localhost:5000`

## Usuário inicial

- Email: `admin@estoque.com`
- Senha: `admin123`

## Notas

- O banco de dados é criado em `main.py\instance\estoque.db`.
- O Flask busca templates em `template/`.
- Se quiser rodar diretamente sem script, use:
  - `python -m venv venv`
  - `venv\Scripts\python.exe -m pip install -r requirements.txt`
  - `venv\Scripts\python.exe main.py\app.py`

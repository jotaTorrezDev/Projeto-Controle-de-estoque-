# 🚀 Guia Completo de Instalação

## 📋 Pré-requisitos

### Windows
- ✅ Python 3.8+ (Download: https://www.python.org/)
- ✅ Git (opcional, Download: https://git-scm.com/)
- ✅ PowerShell 5.1+

### Linux/Mac
- ✅ Python 3.8+
- ✅ pip
- ✅ Git (opcional)

---

## 1️⃣ Método 1: Usando Script de Setup (Recomendado)

### Windows

```powershell
# 1. Abra PowerShell como administrador
# 2. Navegue para a pasta do projeto
cd C:\Usuarios\seu_usuario\Desktop\Projeto-jota

# 3. Execute o setup
.\setup.ps1

# 4. Se der erro de permissão, execute:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process

# 5. Depois tente novamente
.\setup.ps1

# 6. Inicie o servidor
.\run.ps1
```

**Saída Esperada:**
```
Python 3.x.x (...)
Collecting Flask==2.x.x
...
Admin criado: admin@estoque.com / admin123
Pronto para usar!
```

### Linux/Mac

```bash
# 1. Abra terminal
# 2. Navegue para a pasta
cd ~/Desktop/Projeto-jota

# 3. Execute setup
bash setup.sh

# 4. Inicie
bash run.sh
```

---

## 2️⃣ Método 2: Instalação Manual

### Step 1: Criar Ambiente Virtual

**Windows:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Verificação:**
```bash
# Deve mostrar "(venv)" antes do prompt
(venv) PS C:\Users\usuario\...>
```

### Step 2: Instalar Dependências

```bash
pip install --upgrade pip

pip install \
    Flask==2.3.0 \
    Flask-Login==0.6.2 \
    Werkzeug==2.3.0 \
    qrcode==7.4.2 \
    Pillow==10.0.0 \
    python-barcode==1.13.0 \
    pandas==2.0.3 \
    openpyxl==3.1.2
```

**Ou usar arquivo requirements.txt:**
```bash
pip install -r requirements.txt
```

**Verificar instalação:**
```bash
pip list

# Deve mostrar:
# Flask                    2.3.0
# Flask-Login              0.6.2
# Werkzeug                 2.3.0
# python-barcode           1.13.0
# ...
```

### Step 3: Inicializar Banco de Dados

```bash
python main.py/init_db.py

# Saída esperada:
# Admin criado: admin@estoque.com / admin123
# Demo criado: gerente@estoque.com / gerente123 (admin)
# Demo criado: operador@estoque.com / operador123 (admin)
# Demo criado: visitante@estoque.com / visitante123 (admin)
# Banco de dados inicializado com sucesso!
```

### Step 4: Iniciar Servidor

```bash
python main.py/app.py

# Saída esperada:
# WARNING in app.run()
# ...
# Running on http://127.0.0.1:5000
# Press CTRL+C to quit
```

### Step 5: Acessar no Navegador

Abra: `http://localhost:5000`

---

## 3️⃣ Resolvendo Problemas Comuns

### ❌ Erro: "No module named 'flask'"

**Causa:** Ambiente virtual não ativado

**Solução:**
```bash
# Windows
.\venv\Scripts\Activate.ps1

# Linux/Mac
source venv/bin/activate

# Depois:
pip install -r requirements.txt
```

### ❌ Erro: "Permission denied" no setup.ps1

**Solução Windows:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\setup.ps1
```

### ❌ Erro: "sqlite3.OperationalError: unable to open database file"

**Causa:** Pasta instance não existe ou permissão negada

**Solução:**
```bash
# Recrie o banco
python main.py/init_db.py

# Ou delete e crie novamente
rm main.py\instance\estoque.db
python main.py\init_db.py
```

### ❌ Erro: "Port 5000 is already in use"

**Causa:** Outra aplicação usando a porta

**Solução:**
```bash
# Mudar porta em app.py
app.run(debug=True, port=8000)

# Ou encerrar aplicação anterior
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -i :5000
kill -9 <PID>
```

### ❌ Erro: "ModuleNotFoundError" para python-barcode

**Cause:** Biblioteca não instalada

**Solução:**
```bash
# Verificar ambiente virtual ativado
pip install python-barcode

# Ou reinstalar tudo
pip install -r requirements.txt
```

---

## 4️⃣ Verificação de Funcionamento

### Teste 1: Login
```
1. Acesse http://localhost:5000
2. Use: admin@estoque.com / admin123
3. Você deve ver o dashboard
```

### Teste 2: Criar Produto
```
1. Clique em "Produtos"
2. Clique em "Novo Produto"
3. Preencha nome, código, preço
4. Clique em "Salvar"
5. Produto deve aparecer na lista
```

### Teste 3: Gerar Código de Barras
```
1. Clique em "Código de Barras"
2. Selecione um produto
3. Clique em "Gerar"
4. Uma imagem PNG deve aparecer
5. Clique em "Baixar"
```

### Teste 4: Alterar Senha
```
1. Clique em "Perfil"
2. Digite senha atual: admin123
3. Digite nova senha: novasenha123
4. Confirme: novasenha123
5. Clique em "Salvar"
6. Faça logout e login com nova senha
```

---

## 5️⃣ Estrutura do Projeto Instalado

Após instalação bem-sucedida:

```
Projeto-jota/
├── venv/                      # ← Ambiente virtual (não editar)
│   ├── Scripts/               # Windows
│   │   ├── Activate.ps1
│   │   ├── python.exe
│   │   └── pip.exe
│   └── bin/                   # Linux/Mac
│       ├── activate
│       ├── python
│       └── pip
│
├── main.py/                   # ← Código Python
│   ├── app.py                # ← Arquivo principal
│   ├── init_db.py            # ← Inicialização
│   ├── __pycache__/          # ← Cache (não editar)
│   └── instance/             # ← Banco de dados
│       └── estoque.db        # ← SQLite
│
├── template/                  # ← Arquivos HTML
│   ├── base.html             # ← Estrutura
│   ├── login.html
│   ├── dashboard.html
│   ├── estoque.html
│   ├── qrcode.html
│   ├── usuarios.html
│   ├── perfil.html
│   └── ...
│
├── DOCUMENTACAO/             # ← Você está aqui
│   ├── 01-INTRODUCAO.md
│   ├── 02-ARQUITETURA.md
│   └── ...
│
├── requirements.txt          # ← Dependências
├── setup.ps1                 # ← Script setup
├── run.ps1                   # ← Script execução
└── README.md                 # ← Instruções rápidas
```

---

## 6️⃣ Comandos Úteis

### Ativar/Desativar Ambiente

```bash
# Windows - Ativar
.\venv\Scripts\Activate.ps1

# Windows - Desativar
deactivate

# Linux/Mac - Ativar
source venv/bin/activate

# Linux/Mac - Desativar
deactivate
```

### Reinstalar Dependências

```bash
pip install -r requirements.txt --force-reinstall

# Ou limpar cache primeiro
pip cache purge
pip install -r requirements.txt
```

### Atualizar Dependências

```bash
pip install --upgrade pip
pip install --upgrade -r requirements.txt
```

### Gerar novo requirements.txt

```bash
pip freeze > requirements.txt
```

---

## 7️⃣ Configuração de Desenvolvimento

### Debug Mode

```python
# main.py/app.py
if __name__ == '__main__':
    app.run(
        debug=True,         # Auto-reload
        port=5000,
        host='127.0.0.1'
    )
```

### Logs

```bash
# Ver logs no terminal
# Flask mostra automaticamente requisições HTTP
```

### Database Viewer

```bash
# Instalar ferramenta
pip install db-sqlite3

# Ou usar online: https://sqliteviewer.com/
```

---

## 8️⃣ Deploy em Produção

### Não Use Flask em Produção!

Flask é para desenvolvimento. Para produção, use:

**Opção 1: Gunicorn**
```bash
pip install gunicorn

# Executar
gunicorn -w 4 -b 0.0.0.0:5000 'main.py.app:app'
```

**Opção 2: Waitress**
```bash
pip install waitress

# main.py/app.py
from waitress import serve
serve(app, host='0.0.0.0', port=5000)
```

### Com Docker (Avançado)

Criar `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py/app.py"]
```

Build e run:
```bash
docker build -t estoque-app .
docker run -p 5000:5000 estoque-app
```

---

## 9️⃣ Credenciais Padrão

### Admin
- **Email:** `admin@estoque.com`
- **Senha:** `admin123`

### Demo Users
- **Email:** `gerente@estoque.com` | **Senha:** `gerente123`
- **Email:** `operador@estoque.com` | **Senha:** `operador123`
- **Email:** `visitante@estoque.com` | **Senha:** `visitante123`

**Todas são admin no sistema simplificado**

---

## 🔟 Próximos Passos

1. ✅ Sistema instalado
2. ✅ Login funcionando
3. 👉 Customize conforme sua necessidade
4. 👉 Adicione mais funcionalidades
5. 👉 Deploy em servidor

---

**Problemas? Consulte os outros documentos ou crie um issue no repositório!**

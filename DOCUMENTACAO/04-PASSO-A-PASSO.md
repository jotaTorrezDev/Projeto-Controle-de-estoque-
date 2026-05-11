# 📝 Passo a Passo do Desenvolvimento

## Fase 1: Planejamento (Semana 1)

### 1.1 Definir Requisitos

**Perguntas Respondidas:**
- ❓ O que o sistema deve fazer?
- ❓ Quem são os usuários?
- ❓ Que dados precisa armazenar?
- ❓ Qual é o orçamento?
- ❓ Qual é o prazo?

**Requisitos Levantados:**
- ✅ Gerenciar produtos (CRUD)
- ✅ Rastrear movimentações (entrada/saída)
- ✅ Gerar códigos (QR → Barcode)
- ✅ Relatórios
- ✅ Sistema de usuários com permissões
- ✅ Interface web intuitiva

### 1.2 Escolher Stack

**Decisões Tomadas:**

| Decisão | Escolha | Por quê |
|---------|---------|--------|
| Backend | Flask | Leve, rápido para MVP |
| BD | SQLite | Sem configuração, file-based |
| Frontend | HTML + CSS | Simples, sem framework JS |
| Autenticação | Flask-Login | Built-in para Flask |
| Segurança | Werkzeug | Hash de senhas confiável |
| Código Barras | python-barcode | Simples, Code128 nativo |

### 1.3 Arquitetar Sistema

```
Camada de Apresentação (Frontend)
         ↓
Camada de Lógica (Backend Flask)
         ↓
Camada de Dados (SQLite)
```

---

## Fase 2: Setup Inicial (Semana 1-2)

### 2.1 Criar Estrutura de Pastas

```bash
mkdir Projeto-jota
cd Projeto-jota

# Estrutura
mkdir main.py template
touch requirements.txt setup.ps1 run.ps1
```

### 2.2 Criar Virtualenv

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2.3 Instalar Dependências

```bash
pip install Flask Flask-Login Werkzeug python-barcode Pillow pandas openpyxl

# Gerar requirements.txt
pip freeze > requirements.txt
```

### 2.4 Criar Estrutura Flask Básica

```python
# main.py/app.py
from flask import Flask, render_template

app = Flask(__name__, template_folder='../template')
app.secret_key = 'dev-key-123'

@app.route('/')
def index():
    return 'Olá Flask!'

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

**Testar:**
```bash
python main.py/app.py
# Acesse http://localhost:5000
```

---

## Fase 3: Banco de Dados (Semana 2)

### 3.1 Criar Schema

Criar `main.py/init_db.py`:

```python
import sqlite3, os
from werkzeug.security import generate_password_hash

DB_PATH = 'main.py/instance/estoque.db'
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# Tabelas
c.executescript('''
CREATE TABLE usuarios (
    id INTEGER PRIMARY KEY,
    nome TEXT,
    email TEXT UNIQUE,
    senha_hash TEXT,
    cargo TEXT,
    aprovado INTEGER
);

CREATE TABLE produtos (
    id INTEGER PRIMARY KEY,
    nome TEXT,
    codigo TEXT UNIQUE,
    quantidade INTEGER,
    preco REAL
);

CREATE TABLE movimentacoes (
    id INTEGER PRIMARY KEY,
    produto_id INTEGER,
    usuario_id INTEGER,
    tipo TEXT,
    quantidade INTEGER
);
''')

# Admin padrão
c.execute('''
    INSERT INTO usuarios (nome, email, senha_hash, cargo, aprovado)
    VALUES (?, ?, ?, ?, ?)
''', ('Admin', 'admin@test.com', generate_password_hash('admin123'), 'admin', 1))

conn.commit()
conn.close()
```

**Executar:**
```bash
python main.py/init_db.py
```

### 3.2 Criar Função get_db()

```python
# main.py/app.py
import sqlite3

def get_db():
    conn = sqlite3.connect('main.py/instance/estoque.db')
    conn.row_factory = sqlite3.Row
    return conn
```

---

## Fase 4: Autenticação (Semana 2-3)

### 4.1 Criar Modelo de Usuário

```python
# main.py/app.py
from flask_login import UserMixin, LoginManager

class User(UserMixin):
    def __init__(self, row):
        self.id = row['id']
        self.nome = row['nome']
        self.email = row['email']
        self.cargo = row['cargo']

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    db = get_db()
    row = db.execute('SELECT * FROM usuarios WHERE id = ?', (user_id,)).fetchone()
    db.close()
    return User(row) if row else None
```

### 4.2 Criar Rota de Login

```python
from flask import request, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user
from werkzeug.security import check_password_hash

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']
        
        db = get_db()
        usuario = db.execute('SELECT * FROM usuarios WHERE email = ?', (email,)).fetchone()
        db.close()
        
        if usuario and check_password_hash(usuario['senha_hash'], senha):
            login_user(User(usuario))
            return redirect(url_for('dashboard'))
        
        flash('Email ou senha incorretos')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))
```

### 4.3 Criar Template Login

```html
<!-- template/login.html -->
<!DOCTYPE html>
<html>
<head><title>Login</title></head>
<body>
  <form method="POST">
    <input type="email" name="email" placeholder="Email" required>
    <input type="password" name="senha" placeholder="Senha" required>
    <button type="submit">Entrar</button>
  </form>
</body>
</html>
```

---

## Fase 5: CRUD de Produtos (Semana 3)

### 5.1 Rota de Listagem

```python
from flask_login import login_required

@app.route('/estoque')
@login_required
def estoque():
    db = get_db()
    produtos = db.execute('SELECT * FROM produtos').fetchall()
    db.close()
    
    return render_template('estoque.html', produtos=produtos)
```

### 5.2 Rota de Criação

```python
@app.route('/estoque/novo', methods=['GET', 'POST'])
@login_required
def criar_produto():
    if request.method == 'POST':
        nome = request.form['nome']
        codigo = request.form['codigo']
        preco = request.form['preco']
        
        db = get_db()
        try:
            db.execute(
                'INSERT INTO produtos (nome, codigo, preco) VALUES (?,?,?)',
                (nome, codigo, preco)
            )
            db.commit()
            flash('Produto criado!')
        except:
            flash('Erro ao criar produto')
        finally:
            db.close()
        
        return redirect(url_for('estoque'))
    
    return render_template('produto_form.html')
```

### 5.3 Rota de Edição

```python
@app.route('/estoque/<int:pid>/editar', methods=['GET', 'POST'])
@login_required
def editar_produto(pid):
    db = get_db()
    produto = db.execute('SELECT * FROM produtos WHERE id = ?', (pid,)).fetchone()
    
    if request.method == 'POST':
        nome = request.form['nome']
        preco = request.form['preco']
        
        db.execute('UPDATE produtos SET nome=?, preco=? WHERE id=?', (nome, preco, pid))
        db.commit()
        db.close()
        
        return redirect(url_for('estoque'))
    
    db.close()
    return render_template('produto_form.html', produto=produto)
```

### 5.4 Rota de Deleção

```python
@app.route('/estoque/<int:pid>/remover', methods=['POST'])
@login_required
def remover_produto(pid):
    db = get_db()
    db.execute('DELETE FROM produtos WHERE id = ?', (pid,))
    db.commit()
    db.close()
    
    flash('Produto removido!')
    return redirect(url_for('estoque'))
```

### 5.5 Template Listagem

```html
<!-- template/estoque.html -->
<table>
  <tr>
    <th>Nome</th>
    <th>Código</th>
    <th>Preço</th>
    <th>Ações</th>
  </tr>
  
  {% for produto in produtos %}
  <tr>
    <td>{{ produto.nome }}</td>
    <td>{{ produto.codigo }}</td>
    <td>R$ {{ produto.preco }}</td>
    <td>
      <a href="{{ url_for('editar_produto', pid=produto.id) }}">Editar</a>
      <form method="POST" action="{{ url_for('remover_produto', pid=produto.id) }}">
        <button type="submit">Remover</button>
      </form>
    </td>
  </tr>
  {% endfor %}
</table>
```

---

## Fase 6: Geração de Código de Barras (Semana 4)

### 6.1 Criar Tabela

```sql
CREATE TABLE qrcodes (
    id INTEGER PRIMARY KEY,
    hash TEXT UNIQUE,
    produto_ids TEXT,
    imagem_b64 TEXT,
    usuario_id INTEGER,
    criado_em TIMESTAMP
);
```

### 6.2 Implementar Função

```python
import barcode
from barcode.writer import ImageWriter
import io, base64, uuid

def gerar_barcode(produto_id):
    """Gera código de barras para um produto"""
    
    # Criar código
    barcode_obj = barcode.get('code128', str(produto_id), writer=ImageWriter())
    
    # Buffer em memória
    buffer = io.BytesIO()
    barcode_obj.write(buffer, options={
        'module_width': 0.2,
        'module_height': 60,
        'write_text': True
    })
    
    # Base64
    return base64.b64encode(buffer.getvalue()).decode()

@app.route('/qrcode/gerar', methods=['POST'])
@login_required
def gerar_qrcode():
    produto_ids = request.form.getlist('produto_ids')
    
    db = get_db()
    
    for pid in produto_ids:
        imagem_b64 = gerar_barcode(pid)
        
        db.execute(
            'INSERT INTO qrcodes (hash, produto_ids, imagem_b64, usuario_id) VALUES (?,?,?,?)',
            (uuid.uuid4().hex, pid, imagem_b64, current_user.id)
        )
    
    db.commit()
    db.close()
    
    flash('Código gerado!')
    return redirect(url_for('exibir_qrcodes'))
```

### 6.3 Exibir Código

```python
@app.route('/qrcode')
@login_required
def exibir_qrcodes():
    db = get_db()
    codigos = db.execute('SELECT * FROM qrcodes ORDER BY criado_em DESC').fetchall()
    db.close()
    
    return render_template('qrcode.html', codigos=codigos)
```

### 6.4 Template

```html
<!-- template/qrcode.html -->
{% for codigo in codigos %}
  <div class="codigo-item">
    <img src="data:image/png;base64,{{ codigo.imagem_b64 }}" alt="Código {{ codigo.hash }}">
    <a href="data:image/png;base64,{{ codigo.imagem_b64 }}" download="codigo.png">Baixar</a>
  </div>
{% endfor %}
```

---

## Fase 7: Gerenciamento de Usuários (Semana 4)

### 7.1 Rota de Cadastro

```python
@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']
        
        if len(senha) < 8:
            flash('Senha muito curta (mín 8)')
            return redirect(url_for('cadastro'))
        
        db = get_db()
        try:
            db.execute(
                'INSERT INTO usuarios (nome, email, senha_hash, cargo, aprovado) VALUES (?,?,?,?,?)',
                (nome, email, generate_password_hash(senha), 'admin', 0)
            )
            db.commit()
            flash('Cadastro realizado! Aguarde aprovação.')
        except:
            flash('Email já existe!')
        finally:
            db.close()
        
        return redirect(url_for('login'))
    
    return render_template('cadastro.html')
```

### 7.2 Rota de Aprovação (Admin)

```python
@app.route('/usuarios/<int:uid>/aprovar', methods=['POST'])
@login_required
def aprovar_usuario(uid):
    if current_user.cargo != 'admin':
        flash('Sem permissão')
        return redirect(url_for('dashboard'))
    
    db = get_db()
    db.execute('UPDATE usuarios SET aprovado = 1 WHERE id = ?', (uid,))
    db.commit()
    db.close()
    
    flash('Usuário aprovado!')
    return redirect(url_for('usuarios'))
```

### 7.3 Rota de Alteração de Senha

```python
@app.route('/perfil', methods=['GET', 'POST'])
@login_required
def perfil():
    if request.method == 'POST':
        senha_atual = request.form['senha_atual']
        senha_nova = request.form['senha_nova']
        
        db = get_db()
        usuario = db.execute('SELECT senha_hash FROM usuarios WHERE id = ?', (current_user.id,)).fetchone()
        
        if check_password_hash(usuario['senha_hash'], senha_atual):
            if len(senha_nova) >= 8:
                db.execute(
                    'UPDATE usuarios SET senha_hash = ? WHERE id = ?',
                    (generate_password_hash(senha_nova), current_user.id)
                )
                db.commit()
                flash('Senha alterada!')
            else:
                flash('Senha muito curta')
        else:
            flash('Senha atual incorreta')
        
        db.close()
    
    return render_template('perfil.html')
```

---

## Fase 8: Frontend/Templates (Semana 5)

### 8.1 Template Base

```html
<!-- template/base.html -->
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Estoque{% endblock %}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; }
        .container { display: flex; height: 100vh; }
        .sidebar { width: 250px; background: #333; color: white; padding: 20px; }
        .content { flex: 1; overflow-y: auto; padding: 20px; }
        nav a { display: block; padding: 10px; color: white; text-decoration: none; margin: 5px 0; border-radius: 5px; }
        nav a:hover { background: #555; }
        nav a.active { background: #007bff; }
    </style>
</head>
<body>
    <div class="container">
        <div class="sidebar">
            <h2>Estoque</h2>
            <nav>
                <a href="{{ url_for('dashboard') }}">Dashboard</a>
                <a href="{{ url_for('estoque') }}">Produtos</a>
                <a href="{{ url_for('exibir_qrcodes') }}">Código de Barras</a>
                {% if current_user.cargo == 'admin' %}
                    <a href="{{ url_for('usuarios') }}">Usuários</a>
                {% endif %}
                <a href="{{ url_for('perfil') }}">Perfil</a>
                <a href="{{ url_for('logout') }}">Sair</a>
            </nav>
        </div>
        <div class="content">
            {% with messages = get_flashed_messages(with_categories=true) %}
                {% if messages %}
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }}">{{ message }}</div>
                    {% endfor %}
                {% endif %}
            {% endwith %}
            
            {% block content %}{% endblock %}
        </div>
    </div>
</body>
</html>
```

---

## Fase 9: Testes (Semana 5)

### 9.1 Teste Manual

```bash
# 1. Iniciar servidor
python main.py/app.py

# 2. Testar login
# - Acesse http://localhost:5000/login
# - Use: admin@estoque.com / admin123

# 3. Testar CRUD
# - Criar produto
# - Editar produto
# - Remover produto

# 4. Testar código de barras
# - Gerar código
# - Baixar PNG

# 5. Testar usuários
# - Cadastrar novo usuário
# - Aprovar usuário
```

### 9.2 Teste de Funções

```python
def test_login():
    client = app.test_client()
    response = client.post('/login', data={
        'email': 'admin@estoque.com',
        'senha': 'admin123'
    })
    assert response.status_code == 302  # Redirect
    print("✓ Login OK")

def test_criar_produto():
    client = app.test_client()
    client.post('/login', data={'email': 'admin@estoque.com', 'senha': 'admin123'})
    
    response = client.post('/estoque/novo', data={
        'nome': 'Teste',
        'codigo': 'TST001',
        'preco': 99.99
    })
    
    assert response.status_code == 302
    print("✓ Criar Produto OK")
```

---

## Fase 10: Deploy (Semana 6)

### 10.1 Criar Scripts

**setup.ps1:**
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py\init_db.py
```

**run.ps1:**
```powershell
venv\Scripts\activate
python main.py\app.py
```

### 10.2 Testar em Outro PC

1. Copiar pasta para outro computador
2. Executar `setup.ps1`
3. Executar `run.ps1`
4. Acessar `http://localhost:5000`

---

## Resumo do Processo

| Fase | Semana | Atividade |
|------|--------|----------|
| 1 | 1 | Planejamento e stack |
| 2 | 1-2 | Setup Flask + Virtualenv |
| 3 | 2 | Banco de dados |
| 4 | 2-3 | Autenticação |
| 5 | 3 | CRUD de Produtos |
| 6 | 4 | Código de Barras |
| 7 | 4 | Gestão de Usuários |
| 8 | 5 | Templates + Frontend |
| 9 | 5 | Testes |
| 10 | 6 | Deploy |

**Tempo Total: ~6 semanas para MVP funcional**

---

**Próximo: Consulte 05-SETUP.md para instruções de instalação**

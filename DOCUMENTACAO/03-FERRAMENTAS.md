# 🛠️ Ferramentas e Tecnologias Detalhadas

## 1. Backend Python

### 1.1 Python 3.8+

**O quê?** Linguagem de programação interpretada, de alto nível.

**Por quê?**
- Sintaxe limpa e legível
- Comunidade grande
- Muitas bibliotecas disponíveis
- Rápido para prototipar
- Excelente para web

**Como foi usado?**
```python
# Manipulação de strings, listas, dicts
nome = "Produtos"
produtos = []

# Estruturas de controle
if usuario.aprovado:
    # Lógica
    pass

# Funções e classes
def validar_email(email):
    return "@" in email

class User(UserMixin):
    pass
```

---

## 2. Framework Web: Flask

### 2.1 O que é Flask?

**Framework web "micro"** = minimalista, modular, extensível.

Versus Django:
- ❌ Django: Batteries-included (pesado)
- ✅ Flask: Pick what you need (leve)

### 2.2 Instalação
```bash
pip install Flask==2.3.0
```

### 2.3 Recursos Principais

#### 2.3.1 Roteamento
```python
from flask import Flask

app = Flask(__name__)

# GET simples
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# GET com parametro
@app.route('/produto/<int:id>')
def produto_detalhe(id):
    return f"Produto {id}"

# POST
@app.route('/produto/novo', methods=['POST'])
def criar_produto():
    return redirect(url_for('estoque'))

# PUT/DELETE
@app.route('/produto/<id>', methods=['PUT', 'DELETE'])
def atualizar_produto(id):
    pass
```

#### 2.3.2 Templates (Jinja2)
```html
<!-- template/dashboard.html -->
{% extends "base.html" %}

{% block title %}Dashboard{% endblock %}

{% block content %}
  <h1>Bem-vindo, {{ current_user.nome }}!</h1>
  
  {% if produtos %}
    <ul>
    {% for produto in produtos %}
      <li>{{ produto.nome }} - R$ {{ produto.preco }}</li>
    {% endfor %}
    </ul>
  {% else %}
    <p>Nenhum produto cadastrado</p>
  {% endif %}
{% endblock %}
```

#### 2.3.3 Requisições e Respostas
```python
from flask import request, render_template, redirect, jsonify

# Receber dados de formulário
@app.route('/cadastro', methods=['POST'])
def cadastro():
    nome = request.form.get('nome')
    email = request.form.get('email')
    
    # Renderizar template
    return render_template('cadastro.html', nome=nome)

# Redirecionar
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

# Retornar JSON
@app.route('/api/produtos')
def api_produtos():
    produtos = get_all_products()
    return jsonify([{'id': p.id, 'nome': p.nome} for p in produtos])
```

#### 2.3.4 Configuração
```python
app = Flask(__name__, template_folder='../template')
app.secret_key = os.urandom(32)  # Para sessões
app.config['DEBUG'] = True  # Modo desenvolvimento
```

---

## 3. Gerenciamento de Sessão: Flask-Login

### 3.1 O que é?

Biblioteca que gerencia **autenticação e sessões de usuário**.

### 3.2 Instalação
```bash
pip install Flask-Login==0.6.2
```

### 3.3 Funcionalidades

#### 3.3.1 Modelo de Usuário
```python
from flask_login import UserMixin

class User(UserMixin):
    def __init__(self, row):
        self.id = row['id']
        self.nome = row['nome']
        self.email = row['email']
    
    # UserMixin fornece:
    # - is_active
    # - is_authenticated
    # - is_anonymous
    # - get_id()
```

#### 3.3.2 Carregando Usuário
```python
from flask_login import LoginManager

login_manager = LoginManager(app)
login_manager.login_view = 'login'  # Rota se não autenticado

@login_manager.user_loader
def load_user(user_id):
    db = get_db()
    row = db.execute('SELECT * FROM usuarios WHERE id = ?', (user_id,)).fetchone()
    db.close()
    return User(row) if row else None
```

#### 3.3.3 Login
```python
from flask_login import login_user, logout_user, login_required, current_user

@app.route('/login', methods=['POST'])
def fazer_login():
    email = request.form.get('email')
    senha = request.form.get('senha')
    
    usuario = get_user_by_email(email)
    
    if usuario and check_password(usuario.senha_hash, senha):
        login_user(usuario)  # Cria sessão
        return redirect(url_for('dashboard'))
    
    flash('Email ou senha incorretos', 'danger')
    return redirect(url_for('login'))

@app.route('/logout')
@login_required
def fazer_logout():
    logout_user()  # Destroi sessão
    return redirect(url_for('login'))
```

#### 3.3.4 Proteção de Rotas
```python
@app.route('/dashboard')
@login_required  # Apenas usuários autenticados
def dashboard():
    return render_template('dashboard.html', user=current_user)

# Acessar usuário atual
print(current_user.nome)
print(current_user.is_authenticated)
```

---

## 4. Segurança: Werkzeug

### 4.1 O que é?

Utilidades HTTP e WSGI para **segurança e validação**.

### 4.2 Instalação
```bash
pip install Werkzeug==2.3.0
```

### 4.3 Hash de Senhas

#### 4.3.1 Gerar Hash
```python
from werkzeug.security import generate_password_hash

senha = "minhasenha123"
hash_seguro = generate_password_hash(senha)
# Resultado: pbkdf2:sha256:600000$abc123$def456...
```

**Características:**
- ✅ Salt aleatório
- ✅ Múltiplas iterações
- ✅ Não reversível (one-way)
- ✅ Impossível recuperar senha original

#### 4.3.2 Verificar Senha
```python
from werkzeug.security import check_password_hash

hash_salvo = get_user_hash(email)
senha_digitada = request.form.get('senha')

if check_password_hash(hash_salvo, senha_digitada):
    print("Senha correta!")
else:
    print("Senha incorreta!")
```

**Fluxo Seguro:**
```
1. Usuário digita: "senha123"
2. Sistema calcula hash: "pbkdf2:..."
3. Compara com hash salvo no BD
4. Se match: login ok
5. Se não match: erro
6. Senha nunca armazenada em texto plano
```

---

## 5. Banco de Dados: SQLite3

### 5.1 O que é?

**Banco de dados relacional leve**, armazenado em arquivo único.

### 5.2 Características

| Aspecto | SQLite | MySQL | PostgreSQL |
|--------|--------|-------|-----------|
| Setup | Nenhum | Necessário | Necessário |
| Servidor | Não | Sim | Sim |
| Tamanho | ~350KB | Grande | Grande |
| Ideal para | Pequeno/Médio | Grande | Enterprise |

### 5.3 Uso no Projeto

#### 5.3.1 Conexão
```python
import sqlite3

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row  # Retorna como dict
    return conn

# Usar
db = get_db()
usuarios = db.execute('SELECT * FROM usuarios').fetchall()
db.close()
```

#### 5.3.2 CRUD

**CREATE (INSERT)**
```python
db = get_db()
db.execute(
    'INSERT INTO usuarios (nome, email, senha_hash) VALUES (?,?,?)',
    ('João', 'joao@mail.com', 'hash123')
)
db.commit()
db.close()
```

**READ (SELECT)**
```python
db = get_db()
usuarios = db.execute('SELECT * FROM usuarios WHERE cargo = ?', ('admin',)).fetchall()
db.close()
```

**UPDATE**
```python
db = get_db()
db.execute(
    'UPDATE usuarios SET cargo = ? WHERE id = ?',
    ('admin', 1)
)
db.commit()
db.close()
```

**DELETE**
```python
db = get_db()
db.execute('DELETE FROM usuarios WHERE id = ?', (1,))
db.commit()
db.close()
```

#### 5.3.3 Schema (init_db.py)
```python
c.executescript('''
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    cargo TEXT DEFAULT 'admin',
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    codigo TEXT UNIQUE NOT NULL,
    quantidade INTEGER DEFAULT 0,
    preco REAL DEFAULT 0.0
);
''')
```

---

## 6. Geração de Código de Barras: python-barcode

### 6.1 O que é?

Biblioteca para **gerar códigos de barras em Python**.

### 6.2 Instalação
```bash
pip install python-barcode==1.13.0
```

### 6.3 Tipos Suportados

- CODE128 ✅ (usado no projeto)
- EAN13, EAN8
- UPCA, UPCE
- Code39, Code93
- ISBN, ISSN
- etc

### 6.4 Como Usar

#### 6.4.1 Gerar e Salvar
```python
from barcode import get
from barcode.writer import ImageWriter

# Criar código
barcode_obj = get('code128', '123456789', writer=ImageWriter())

# Salvar em arquivo
barcode_obj.save('meu_codigo')  # meu_codigo.png

# Salvar em memória (buffer)
import io
buffer = io.BytesIO()
barcode_obj.write(buffer)
conteudo_png = buffer.getvalue()
```

#### 6.4.2 Com Opções
```python
barcode_obj = get('code128', 'PROD001', writer=ImageWriter())
barcode_obj.write(buffer, options={
    'module_width': 0.2,        # Largura das barras
    'module_height': 60,        # Altura
    'font_size': 14,            # Texto
    'text_distance': 4,         # Distância do texto
    'quiet_zone': 6,            # Espaço em branco
    'write_text': True          # Mostrar número
})
```

#### 6.4.3 Converter para Base64
```python
import base64

# PNG em bytes → Base64 (string)
imagem_b64 = base64.b64encode(buffer.getvalue()).decode()

# Salvar no banco
db.execute(
    'INSERT INTO qrcodes (hash, imagem_b64) VALUES (?,?)',
    ('ABC123', imagem_b64)
)

# Usar em HTML
# <img src="data:image/png;base64,{{ imagem_b64 }}">
```

#### 6.4.4 No Projeto
```python
def gerar_barcode(produto_ids):
    for pid in produto_ids:
        produto = get_produto(pid)
        
        # Gerar
        code = barcode.get('code128', str(pid), writer=ImageWriter())
        
        # Buffer
        buf = io.BytesIO()
        code.write(buf, options={'write_text': True})
        
        # Base64
        b64 = base64.b64encode(buf.getvalue()).decode()
        
        # Salvar
        db.execute(
            'INSERT INTO qrcodes (hash, produto_ids, imagem_b64, usuario_id) VALUES (?,?,?,?)',
            (uuid.uuid4().hex, str(pid), b64, current_user.id)
        )
    
    db.commit()
```

---

## 7. Processamento de Imagens: Pillow

### 7.1 O que é?

Biblioteca para **criar, editar e converter imagens**.

### 7.2 Instalação
```bash
pip install Pillow==10.0.0
```

### 7.3 Funcionalidades

```python
from PIL import Image, ImageDraw

# Abrir imagem
img = Image.open('codigo.png')

# Redimensionar
img_redimensionada = img.resize((200, 100))

# Recortar
img_recortada = img.crop((10, 10, 100, 100))

# Converter formato
img.save('codigo.jpg')  # PNG → JPG

# Desenhar
draw = ImageDraw.Draw(img)
draw.text((10, 10), "Texto")
img.save('codigo_com_texto.png')
```

---

## 8. Processamento de Dados: Pandas

### 8.1 O que é?

Biblioteca para **análise e manipulação de dados**.

### 8.2 Instalação
```bash
pip install pandas==2.0.3
```

### 8.3 Uso

```python
import pandas as pd

# Criar DataFrame
df = pd.DataFrame([
    {'nome': 'Produto A', 'preco': 100},
    {'nome': 'Produto B', 'preco': 200},
])

# Filtrar
filtrado = df[df['preco'] > 150]

# Agrupar
por_categoria = df.groupby('categoria').sum()

# Exportar Excel
df.to_excel('relatorio.xlsx', index=False)

# Ler Excel
df_lido = pd.read_excel('relatorio.xlsx')
```

---

## 9. Manipulação Excel: openpyxl

### 9.1 O que é?

Biblioteca para **ler/escrever arquivos Excel (.xlsx)**.

### 9.2 Instalação
```bash
pip install openpyxl==3.1.2
```

### 9.3 Uso

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

# Criar workbook
wb = Workbook()
ws = wb.active
ws.title = "Produtos"

# Adicionar cabeçalho
ws['A1'] = "Nome"
ws['B1'] = "Preço"

# Estilo
ws['A1'].font = Font(bold=True)
ws['A1'].fill = PatternFill(start_color="CCCCCC", fill_type="solid")

# Dados
ws['A2'] = "Produto A"
ws['B2'] = 100

# Salvar
wb.save('relatorio.xlsx')

# Ler
from openpyxl import load_workbook
wb_lido = load_workbook('relatorio.xlsx')
```

---

## 10. Template Engine: Jinja2

### 10.1 O que é?

**Engine para renderizar templates HTML** com variáveis e lógica.

### 10.2 Características

#### 10.2.1 Variáveis
```html
<h1>{{ titulo }}</h1>
<p>Bem-vindo, {{ user.nome }}!</p>
```

#### 10.2.2 Condicional
```html
{% if usuario.aprovado %}
  <p>Usuário aprovado!</p>
{% elif usuario.pendente %}
  <p>Aguardando aprovação...</p>
{% else %}
  <p>Usuário rejeitado</p>
{% endif %}
```

#### 10.2.3 Loop
```html
<ul>
{% for produto in produtos %}
  <li>{{ produto.nome }} - R$ {{ produto.preco }}</li>
{% endfor %}
</ul>
```

#### 10.2.4 Herança
```html
<!-- base.html -->
<!DOCTYPE html>
<html>
<head>
  <title>{% block title %}Meu Site{% endblock %}</title>
</head>
<body>
  {% block content %}{% endblock %}
</body>
</html>

<!-- pagina.html -->
{% extends "base.html" %}

{% block title %}Página Específica{% endblock %}

{% block content %}
  <h1>Conteúdo</h1>
{% endblock %}
```

#### 10.2.5 Filtros
```html
{{ texto|upper }}           <!-- MAIÚSCULA -->
{{ numero|round(2) }}       <!-- 2 casas decimais -->
{{ lista|length }}          <!-- Tamanho da lista -->
{{ data|strftime("%d/%m") }} <!-- Formatar data -->
```

---

## 11. Virtualenv (Python)

### 11.1 O que é?

**Isolamento de ambiente Python** por projeto.

### 11.2 Por quê?

```
Sem virtualenv:
pip install library  # Instalado globalmente
Problema: Versão diferente em outro projeto quebra tudo

Com virtualenv:
projeto1/
  venv/  # Python isolado, biblioteca v1.0
projeto2/
  venv/  # Python isolado, biblioteca v2.0
```

### 11.3 Uso

```bash
# Criar
python -m venv venv

# Ativar (Windows)
venv\Scripts\activate

# Ativar (Linux/Mac)
source venv/bin/activate

# Desativar
deactivate
```

---

## 12. HTML5 + CSS3

### 12.1 HTML5
```html
<!-- Structure -->
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width">
  <title>Título</title>
</head>
<body>
  <header>Cabeçalho</header>
  <nav>Menu</nav>
  <main>Conteúdo Principal</main>
  <footer>Rodapé</footer>
</body>
</html>
```

### 12.2 CSS3
```css
/* Variáveis CSS */
:root {
  --cor-primaria: #007bff;
  --cor-fundo: #f5f5f5;
}

/* Flexbox */
.container {
  display: flex;
  justify-content: center;
  gap: 20px;
}

/* Grid */
.grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}

/* Responsivo */
@media (max-width: 768px) {
  .container { flex-direction: column; }
}
```

---

**Todos os componentes trabalham juntos para criar o sistema completo!**

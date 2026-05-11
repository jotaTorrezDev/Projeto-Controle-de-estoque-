# 🏗️ Arquitetura do Sistema

## 1. Padrão Arquitetural: MVC Simplificado

O projeto segue o padrão **MVC (Model-View-Controller)** adaptat para Flask:

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENTE (Browser)                    │
│                  HTML + CSS + Formulários               │
└────────────────────┬────────────────────────────────────┘
                     │
                     ↓
         ┌───────────────────────────┐
         │   FLASK (app.py)          │  ← Controller
         │  - Rotas                  │
         │  - Lógica de Negócio      │
         │  - Autenticação           │
         └────────────┬──────────────┘
                      │
        ┌─────────────┴─────────────┐
        ↓                           ↓
    ┌────────────┐          ┌───────────────┐
    │  Templates │          │  SQLite DB    │  ← Model
    │  (Jinja2)  │  ← View  │  - Usuários   │
    └────────────┘          │  - Produtos   │
                            │  - Movimentos │
                            │  - Códigos    │
                            └───────────────┘
```

---

## 2. Componentes Principais

### 2.1 CONTROLLER (main.py/app.py)

**Responsabilidades:**
- Receber requisições HTTP
- Executar lógica de negócio
- Validar dados
- Gerenciar autenticação
- Retornar respostas

**Funções Principais:**
```python
# Autenticação
@app.route('/login', methods=['GET', 'POST'])
def login(): ...

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro(): ...

# Produtos
@app.route('/estoque')
def estoque(): ...

@app.route('/estoque/novo', methods=['GET', 'POST'])
def produto_novo(): ...

# Códigos de Barras
@app.route('/qrcode')
def gerar_qrcode(): ...

# Usuários
@app.route('/usuarios')
def usuarios(): ...

# Perfil
@app.route('/perfil', methods=['GET', 'POST'])
def perfil(): ...
```

### 2.2 MODELS (main.py/init_db.py)

**Banco de Dados SQLite:**

#### Tabela: usuarios
```sql
CREATE TABLE usuarios (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nome        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    senha_hash  TEXT NOT NULL,
    cargo       TEXT NOT NULL DEFAULT 'visitante',
    ativo       INTEGER NOT NULL DEFAULT 1,
    aprovado    INTEGER NOT NULL DEFAULT 0,
    criado_em   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Tabela: produtos
```sql
CREATE TABLE produtos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nome        TEXT NOT NULL,
    codigo      TEXT NOT NULL UNIQUE,
    quantidade  INTEGER NOT NULL DEFAULT 0,
    categoria   TEXT DEFAULT '',
    localizacao TEXT DEFAULT '',
    preco       REAL DEFAULT 0.0,
    criado_em   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Tabela: movimentacoes
```sql
CREATE TABLE movimentacoes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    produto_id  INTEGER NOT NULL REFERENCES produtos(id),
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id),
    tipo        TEXT NOT NULL CHECK(tipo IN ('entrada','saida')),
    quantidade  INTEGER NOT NULL,
    observacao  TEXT DEFAULT '',
    data        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Tabela: qrcodes
```sql
CREATE TABLE qrcodes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    hash        TEXT NOT NULL UNIQUE,
    produto_ids TEXT NOT NULL,
    imagem_b64  TEXT NOT NULL,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id),
    criado_em   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2.3 VIEWS (template/*.html)

**Arquivos HTML com Jinja2:**

| Arquivo | Função |
|---------|--------|
| `base.html` | Layout base com sidebar |
| `login.html` | Tela de login |
| `cadastro.html` | Registro de novo usuário |
| `dashboard.html` | Painel principal |
| `estoque.html` | CRUD de produtos |
| `qrcode.html` | Geração de códigos |
| `usuarios.html` | Gestão de usuários |
| `perfil.html` | Alteração de senha |
| `relatorios.html` | Relatórios |

---

## 3. Fluxo de Dados

### 3.1 Fluxo de Login
```
1. Usuário acessa /login
2. Flask renderiza template login.html
3. Usuário preenche email + senha
4. POST para /login
5. Flask valida credenciais no banco
6. Se correto: cria sessão, redireciona para /dashboard
7. Se errado: mostra erro, volta para /login
```

### 3.2 Fluxo de Cadastro de Produto
```
1. Admin acessa /estoque/novo
2. Flask renderiza template produto_form.html
3. Admin preenche nome, código, quantidade
4. POST para /estoque/novo
5. Flask valida dados
6. Insere no banco (produtos table)
7. Redireciona para /estoque com sucesso
```

### 3.3 Fluxo de Geração de Código de Barras
```
1. Admin acessa /qrcode
2. Flask carrega lista de produtos
3. Admin seleciona produtos e clica "Gerar"
4. POST para /qrcode/gerar com lista de IDs
5. Flask itera produtos e gera Code128 para cada
6. Converte para base64
7. Salva na tabela qrcodes
8. Renderiza page com imagem gerada
9. Usuário pode baixar PNG
```

---

## 4. Sistema de Autenticação e Permissões

### 4.1 Modelo de Usuário
```python
class User(UserMixin):
    def __init__(self, row):
        self.id       = row['id']
        self.nome     = row['nome']
        self.email    = row['email']
        self.cargo    = row['cargo']
        self.ativo    = row['ativo']
        self.aprovado = row['aprovado']

    def tem_permissao(self, recurso):
        return recurso in PERMISSOES.get(self.cargo, [])
```

### 4.2 Cargos e Permissões

**Admin (Único Cargo Disponível):**
```python
CARGOS = {
    'admin': {'label': 'Administrador', 'nivel': 1},
}

PERMISSOES = {
    'admin': ['dashboard','estoque','qrcode','usuarios','relatorios','movimentacoes'],
}
```

### 4.3 Decorators de Proteção

```python
# Requer login
@app.route('/dashboard')
@login_required
def dashboard(): ...

# Requer permissão específica
@app.route('/usuarios')
@login_required
@requer_permissao('usuarios')
def usuarios(): ...

# Requer cargo específico
@app.route('/estoque/<int:pid>/remover', methods=['POST'])
@login_required
@requer_cargo('admin')
def produto_remover(pid): ...
```

---

## 5. Fluxo de Ciclo de Vida de Usuário

```
┌─────────────────────┐
│   Novo Usuário      │
│ (email + senha)     │
└──────────┬──────────┘
           │
           ↓ POST /cadastro
┌─────────────────────────────┐
│   Status: Pendente          │
│   Aprovado: 0 (não)         │
│   Cargo: visitante (default)│
└──────────┬──────────────────┘
           │
    Admin visualiza em /usuarios
           │
           ↓ Click "Aprovar"
┌─────────────────────────────┐
│   Status: Aprovado          │
│   Aprovado: 1 (sim)         │
│   Cargo: admin (automático) │
└──────────┬──────────────────┘
           │
           ↓ POST /login
┌─────────────────────────────┐
│   Sessão criada             │
│   Acesso total ao sistema   │
└─────────────────────────────┘
```

---

## 6. Segurança

### 6.1 Hash de Senhas
```python
from werkzeug.security import generate_password_hash, check_password_hash

# Ao criar usuário
senha_hash = generate_password_hash('senha_usuario')

# Ao validar login
check_password_hash(senha_hash, 'senha_digitada')
```

### 6.2 Proteção de Sessão
- Flask-Login mantém sessão
- Cookies com secret_key seguro
- Logout invalida sessão
- Acesso a rotas requer login válido

### 6.3 Validação de Entrada
- Todos os formulários validam dados
- Email único verificado no banco
- Senha mínima de 8 caracteres
- Emails checados com regex

---

## 7. Geração de Códigos de Barras

### 7.1 Tecnologia: python-barcode
```python
from barcode import get
from barcode.writer import ImageWriter
import io

# Gerar Code128
barcode_obj = get('code128', 'CODIGO123', writer=ImageWriter())

# Salvar em bytes
buffer = io.BytesIO()
barcode_obj.write(buffer, options={
    'module_width': 0.2,
    'module_height': 60,
    'font_size': 14,
    'text_distance': 4,
    'quiet_zone': 6,
    'write_text': True
})

# Converter para base64 para salvar no BD
imagem_b64 = base64.b64encode(buffer.getvalue()).decode()
```

### 7.2 Formato: Code128
- **Tipo:** Código de barras linear
- **Capacidade:** Até 48 caracteres
- **Uso:** Produtos, logística
- **Vantagem:** Mais leve que QR Code
- **Desvantagem:** Sem URL, só para ID

---

## 8. Relatórios e Exportação

### 8.1 Excel
```python
import pandas as pd
from openpyxl import Workbook

# Ler do banco
produtos = db.execute('SELECT * FROM produtos').fetchall()

# Criar DataFrame
df = pd.DataFrame(produtos)

# Salvar Excel
df.to_excel('relatorio.xlsx', index=False)
```

### 8.2 Filtros
- Por categoria
- Por data
- Por quantidade
- Por localização

---

## 9. Integração com Banco de Dados

### 9.1 Conexão SQLite
```python
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row  # Retorna dict
    return conn
```

### 9.2 Queries Típicas
```python
# SELECT
usuarios = db.execute('SELECT * FROM usuarios').fetchall()

# INSERT
db.execute('INSERT INTO produtos (nome, codigo) VALUES (?, ?)',
           ('Produto', 'COD001'))

# UPDATE
db.execute('UPDATE produtos SET quantidade = ? WHERE id = ?',
           (50, 1))

# DELETE
db.execute('DELETE FROM produtos WHERE id = ?', (1,))

# Commit
db.commit()
```

---

## 10. Tratamento de Erros

### 10.1 Erros Comuns
- `BuildError`: Rota não encontrada
- `OperationalError`: Banco inacessível
- `IntegrityError`: Duplicação de chave única
- `ValidationError`: Dados inválidos

### 10.2 Flashes de Feedback
```python
flash('Operação realizada com sucesso!', 'success')
flash('Erro ao processar solicitação!', 'danger')
flash('Atenção: Verifique os dados', 'warning')
flash('Informação importante', 'info')
```

---

**Fim da Arquitetura - Consulte outros documentos para mais detalhes**

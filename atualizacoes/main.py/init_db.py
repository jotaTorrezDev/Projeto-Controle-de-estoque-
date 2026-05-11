import sqlite3, os
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(__file__)
INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')
os.makedirs(INSTANCE_DIR, exist_ok=True)
DB = os.path.join(INSTANCE_DIR, 'estoque.db')

conn = sqlite3.connect(DB)
c = conn.cursor()

c.executescript('''
CREATE TABLE IF NOT EXISTS usuarios (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nome        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    senha_hash  TEXT NOT NULL,
    cargo       TEXT NOT NULL DEFAULT 'visitante',
    ativo       INTEGER NOT NULL DEFAULT 1,
    aprovado    INTEGER NOT NULL DEFAULT 0,
    criado_em   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS produtos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nome        TEXT NOT NULL,
    codigo      TEXT NOT NULL UNIQUE,
    quantidade  INTEGER NOT NULL DEFAULT 0,
    categoria   TEXT DEFAULT '',
    localizacao TEXT DEFAULT '',
    preco       REAL DEFAULT 0.0,
    criado_em   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS movimentacoes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    produto_id  INTEGER NOT NULL REFERENCES produtos(id),
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id),
    tipo        TEXT NOT NULL CHECK(tipo IN ('entrada','saida')),
    quantidade  INTEGER NOT NULL,
    observacao  TEXT DEFAULT '',
    data        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS qrcodes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    hash        TEXT NOT NULL UNIQUE,
    produto_ids TEXT NOT NULL,
    imagem_b64  TEXT NOT NULL,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id),
    criado_em   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
''')

# ── Usuário admin padrão ──────────────────────────────────────────────────────
existe = c.execute("SELECT id FROM usuarios WHERE email='admin@estoque.com'").fetchone()
if not existe:
    c.execute(
        "INSERT INTO usuarios (nome, email, senha_hash, cargo, ativo, aprovado) VALUES (?,?,?,?,?,?)",
        ('Administrador', 'admin@estoque.com', generate_password_hash('admin123'), 'admin', 1, 1)
    )
    print("Admin criado: admin@estoque.com / admin123")

# ── Usuários de demo ──────────────────────────────────────────────────────────
usuarios_demo = [
    ('Gerente Demo', 'gerente@estoque.com', 'gerente123', 'gerente'),
    ('Operador Demo', 'operador@estoque.com', 'operador123', 'operador'),
    ('Visitante Demo', 'visitante@estoque.com', 'visitante123', 'visitante'),
]

for nome, email, senha, cargo in usuarios_demo:
    existe = c.execute("SELECT id FROM usuarios WHERE email=?", (email,)).fetchone()
    if not existe:
        c.execute(
            "INSERT INTO usuarios (nome, email, senha_hash, cargo, ativo, aprovado) VALUES (?,?,?,?,?,?)",
            (nome, email, generate_password_hash(senha), cargo, 1, 1)
        )
        print(f"Demo criado: {email} / {senha} ({cargo})")

# ── Produtos de exemplo ───────────────────────────────────────────────────────
produtos_exemplo = [
    ('Notebook Dell Inspiron', 'NB-001', 15, 'Informática',   'Prateleira A1', 3499.90),
    ('Mouse Logitech MX',      'MS-001', 42, 'Periféricos',   'Gaveta B2',      189.90),
    ('Teclado Mecânico',       'TC-001', 28, 'Periféricos',   'Gaveta B3',      349.00),
    ('Monitor 24" Full HD',    'MN-001',  9, 'Informática',   'Prateleira A2',  899.00),
    ('Cabo HDMI 2m',           'CB-001', 60, 'Acessórios',    'Caixa C1',        29.90),
    ('Headset USB',            'HS-001', 18, 'Periféricos',   'Gaveta B4',      219.00),
    ('Webcam HD 1080p',        'WC-001', 11, 'Periféricos',   'Gaveta B5',      289.00),
    ('SSD 480GB',              'SS-001', 25, 'Armazenamento', 'Prateleira A3',  299.90),
    ('Memória RAM 8GB DDR4',   'MR-001', 33, 'Componentes',   'Gaveta C2',      189.00),
    ('Fonte ATX 600W',         'FT-001',  7, 'Componentes',   'Prateleira A4',  259.00),
]

for p in produtos_exemplo:
    existe = c.execute("SELECT id FROM produtos WHERE codigo=?", (p[1],)).fetchone()
    if not existe:
        c.execute(
            "INSERT INTO produtos (nome,codigo,quantidade,categoria,localizacao,preco) VALUES (?,?,?,?,?,?)", p
        )

conn.commit()
conn.close()
print("Banco de dados inicializado com sucesso!")
print(f"Arquivo: {DB}")

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os, json, uuid, io, base64
from functools import wraps
from datetime import datetime

# ── App & Config ──────────────────────────────────────────────────────────────
TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), '..', 'template')
app = Flask(__name__, template_folder=TEMPLATE_DIR)
app.secret_key = os.urandom(32)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Faça login para continuar.'

INSTANCE_DIR = os.path.join(os.path.dirname(__file__), 'instance')
os.makedirs(INSTANCE_DIR, exist_ok=True)
DB = os.path.join(INSTANCE_DIR, 'estoque.db')

CARGOS = {
    'admin':    {'label': 'Administrador', 'nivel': 4},
    'gerente':  {'label': 'Gerente',       'nivel': 3},
    'operador': {'label': 'Operador',      'nivel': 2},
    'visitante':{'label': 'Visitante',     'nivel': 1},
}

PERMISSOES = {
    'admin':    ['dashboard','estoque','qrcode','usuarios','relatorios','movimentacoes'],
    'gerente':  ['dashboard','estoque','qrcode','relatorios','movimentacoes'],
    'operador': ['dashboard','estoque','qrcode','movimentacoes'],
    'visitante':['dashboard'],
}

# ── Banco de Dados ────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

# ── Modelo de Usuário ─────────────────────────────────────────────────────────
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

    def get_id(self):
        return str(self.id)

@login_manager.user_loader
def load_user(user_id):
    db = get_db()
    row = db.execute('SELECT * FROM usuarios WHERE id = ?', (user_id,)).fetchone()
    db.close()
    return User(row) if row else None

# ── Decoradores de permissão ──────────────────────────────────────────────────
def requer_permissao(recurso):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('login'))
            if not current_user.tem_permissao(recurso):
                flash('Acesso negado para seu cargo.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return wrapped
    return decorator

def requer_cargo(cargo_minimo):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('login'))
            if CARGOS[current_user.cargo]['nivel'] < CARGOS[cargo_minimo]['nivel']:
                flash('Acesso negado para seu cargo.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return wrapped
    return decorator

# ── Autenticação ──────────────────────────────────────────────────────────────
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        senha = request.form.get('senha', '')
        db = get_db()
        row = db.execute('SELECT * FROM usuarios WHERE email = ?', (email,)).fetchone()
        db.close()
        if row and check_password_hash(row['senha_hash'], senha):
            user = User(row)
            if not user.ativo:
                flash('Conta desativada. Contate o administrador.', 'danger')
            elif not user.aprovado:
                flash('Conta aguardando aprovação do administrador.', 'warning')
            else:
                login_user(user)
                return redirect(url_for('dashboard'))
        else:
            flash('E-mail ou senha incorretos.', 'danger')
    return render_template('login.html')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        nome  = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip().lower()
        senha = request.form.get('senha', '')
        conf  = request.form.get('confirmar_senha', '')
        if not all([nome, email, senha, conf]):
            flash('Preencha todos os campos.', 'danger')
        elif senha != conf:
            flash('As senhas não coincidem.', 'danger')
        elif len(senha) < 8:
            flash('A senha precisa ter pelo menos 8 caracteres.', 'danger')
        else:
            db = get_db()
            existe = db.execute('SELECT id FROM usuarios WHERE email = ?', (email,)).fetchone()
            if existe:
                flash('Este e-mail já está cadastrado.', 'danger')
            else:
                db.execute(
                    'INSERT INTO usuarios (nome, email, senha_hash, cargo, ativo, aprovado) VALUES (?,?,?,?,?,?)',
                    (nome, email, generate_password_hash(senha), 'visitante', 1, 0)
                )
                db.commit()
                flash('Conta criada! Aguarde a aprovação do administrador.', 'success')
                return redirect(url_for('login'))
            db.close()
    return render_template('cadastro.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# ── Dashboard ─────────────────────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    total_produtos = db.execute('SELECT COUNT(*) as c FROM produtos').fetchone()['c']
    total_usuarios = db.execute('SELECT COUNT(*) as c FROM usuarios WHERE aprovado=1').fetchone()['c']
    total_qrs      = db.execute('SELECT COUNT(*) as c FROM qrcodes').fetchone()['c']
    if current_user.cargo == 'admin':
        movs_recentes = db.execute(
            '''SELECT m.*, p.nome as prod_nome, u.nome as user_nome
               FROM movimentacoes m
               JOIN produtos p ON p.id = m.produto_id
               JOIN usuarios u ON u.id = m.usuario_id
               ORDER BY m.data DESC LIMIT 8'''
        ).fetchall()
    else:
        movs_recentes = db.execute(
            '''SELECT m.*, p.nome as prod_nome, u.nome as user_nome
               FROM movimentacoes m
               JOIN produtos p ON p.id = m.produto_id
               JOIN usuarios u ON u.id = m.usuario_id
               WHERE m.usuario_id = ?
               ORDER BY m.data DESC LIMIT 8''',
            (current_user.id,)
        ).fetchall()
    pendentes = 0
    if current_user.tem_permissao('usuarios'):
        pendentes = db.execute('SELECT COUNT(*) as c FROM usuarios WHERE aprovado=0').fetchone()['c']
    db.close()
    return render_template('dashboard.html',
        total_produtos=total_produtos,
        total_usuarios=total_usuarios,
        total_qrs=total_qrs,
        movs_recentes=movs_recentes,
        pendentes=pendentes,
    )

# ── Estoque ───────────────────────────────────────────────────────────────────
@app.route('/estoque')
@login_required
@requer_permissao('dashboard')
def estoque():
    q      = request.args.get('q', '')
    db     = get_db()
    if q:
        produtos = db.execute(
            'SELECT * FROM produtos WHERE nome LIKE ? OR codigo LIKE ? ORDER BY nome',
            (f'%{q}%', f'%{q}%')
        ).fetchall()
    else:
        produtos = db.execute('SELECT * FROM produtos ORDER BY nome').fetchall()
    db.close()
    return render_template('estoque.html', produtos=produtos, q=q)

@app.route('/estoque/novo', methods=['GET', 'POST'])
@login_required
@requer_permissao('estoque')
def produto_novo():
    if request.method == 'POST':
        nome       = request.form.get('nome', '').strip()
        codigo     = request.form.get('codigo', '').strip()
        quantidade = request.form.get('quantidade', 0)
        categoria  = request.form.get('categoria', '').strip()
        localizacao= request.form.get('localizacao', '').strip()
        preco      = request.form.get('preco', 0)
        if not nome or not codigo:
            flash('Nome e código são obrigatórios.', 'danger')
        else:
            db = get_db()
            try:
                db.execute(
                    'INSERT INTO produtos (nome, codigo, quantidade, categoria, localizacao, preco) VALUES (?,?,?,?,?,?)',
                    (nome, codigo, int(quantidade), categoria, localizacao, float(preco))
                )
                db.commit()
                flash(f'Produto "{nome}" adicionado com sucesso!', 'success')
                return redirect(url_for('estoque'))
            except sqlite3.IntegrityError:
                flash('Código de produto já existe.', 'danger')
            finally:
                db.close()
    return render_template('produto_form.html', produto=None)

@app.route('/estoque/importar', methods=['GET', 'POST'])
@login_required
@requer_permissao('estoque')
def importar_produtos():
    if request.method == 'POST':
        arquivo = request.files.get('planilha')
        if not arquivo or not arquivo.filename:
            flash('Selecione um arquivo de planilha.', 'danger')
            return redirect(url_for('importar_produtos'))
        
        if not arquivo.filename.endswith(('.xlsx', '.xls', '.csv')):
            flash('Apenas arquivos Excel (.xlsx, .xls) ou CSV são suportados.', 'danger')
            return redirect(url_for('importar_produtos'))
        
        import pandas as pd
        import io
        
        try:
            if arquivo.filename.endswith('.csv'):
                df = pd.read_csv(io.BytesIO(arquivo.read()))
            else:
                df = pd.read_excel(io.BytesIO(arquivo.read()))
        except Exception as e:
            flash(f'Erro ao ler a planilha: {str(e)}', 'danger')
            return redirect(url_for('importar_produtos'))
        
        # Normalizar nomes das colunas (remover espaços, lowercase)
        df.columns = df.columns.str.strip().str.lower()
        
        # Mapear colunas esperadas
        colunas_esperadas = {
            'codigo': ['codigo', 'código', 'code', 'sku'],
            'nome': ['nome', 'name', 'produto', 'product'],
            'quantidade': ['quantidade', 'quantity', 'qtd', 'qty'],
            'categoria': ['categoria', 'category', 'cat'],
            'localizacao': ['localizacao', 'localização', 'location', 'loc'],
            'preco': ['preco', 'preço', 'price', 'valor']
        }
        
        mapeamento = {}
        for campo, possiveis in colunas_esperadas.items():
            for col in df.columns:
                if col in possiveis:
                    mapeamento[campo] = col
                    break
        
        if 'codigo' not in mapeamento or 'nome' not in mapeamento:
            flash('A planilha deve ter pelo menos as colunas "codigo" e "nome".', 'danger')
            return redirect(url_for('importar_produtos'))
        
        db = get_db()
        adicionados = 0
        atualizados = 0
        erros = []
        produtos_ids = []
        
        for idx, row in df.iterrows():
            try:
                codigo = str(row[mapeamento['codigo']]).strip()
                nome = str(row[mapeamento['nome']]).strip()
                
                if not codigo or not nome:
                    erros.append(f'Linha {idx+2}: Código ou nome vazio')
                    continue
                
                quantidade = int(row.get(mapeamento.get('quantidade', ''), 0) or 0)
                categoria = str(row.get(mapeamento.get('categoria', ''), '')).strip()
                localizacao = str(row.get(mapeamento.get('localizacao', ''), '')).strip()
                preco = float(row.get(mapeamento.get('preco', ''), 0) or 0)
                
                # Inferir categoria se não especificada
                if not categoria:
                    categoria = inferir_categoria(codigo, nome)
                
                # Verificar se produto já existe
                existente = db.execute('SELECT id, quantidade FROM produtos WHERE codigo = ?', (codigo,)).fetchone()
                if existente:
                    # Atualizar quantidade (adicionar à existente)
                    nova_qtd = existente['quantidade'] + quantidade
                    db.execute(
                        'UPDATE produtos SET quantidade = ?, categoria = ?, localizacao = ?, preco = ? WHERE id = ?',
                        (nova_qtd, categoria, localizacao, preco, existente['id'])
                    )
                    atualizados += 1
                    produtos_ids.append(existente['id'])
                else:
                    # Inserir novo
                    cursor = db.execute(
                        'INSERT INTO produtos (nome, codigo, quantidade, categoria, localizacao, preco) VALUES (?,?,?,?,?,?)',
                        (nome, codigo, quantidade, categoria, localizacao, preco)
                    )
                    adicionados += 1
                    produtos_ids.append(cursor.lastrowid)
                    
            except Exception as e:
                erros.append(f'Linha {idx+2}: {str(e)}')
        
        db.commit()
        db.close()
        
        mensagem = f'Importação concluída: {adicionados} adicionados, {atualizados} atualizados.'
        if erros:
            mensagem += f' Erros: {len(erros)} linhas com problemas.'
            flash(mensagem, 'warning')
        else:
            flash(mensagem, 'success')
        
        # Redirecionar para QR code com produtos selecionados
        if produtos_ids:
            return redirect(url_for('qrcode_page') + f'?selecionados={",".join(map(str, produtos_ids))}')
        else:
            return redirect(url_for('estoque'))
    
    return render_template('importar_produtos.html')

def inferir_categoria(codigo, nome):
    """Inferir categoria baseada no código ou nome"""
    codigo_lower = codigo.lower()
    nome_lower = nome.lower()
    
    categorias = {
        'informática': ['nb', 'notebook', 'pc', 'computador', 'monitor', 'mn', 'teclado', 'tc', 'mouse', 'ms'],
        'periféricos': ['headset', 'hs', 'webcam', 'wc', 'mouse', 'ms', 'teclado', 'tc'],
        'armazenamento': ['ssd', 'ss', 'hd', 'hdd', 'pen drive', 'usb'],
        'componentes': ['ram', 'mr', 'fonte', 'ft', 'placa', 'motherboard', 'cpu', 'gpu'],
        'acessórios': ['cabo', 'cb', 'adaptador', 'conector'],
        'eletrônicos': ['fone', 'auricular', 'carregador']
    }
    
    for cat, keywords in categorias.items():
        if any(kw in codigo_lower or kw in nome_lower for kw in keywords):
            return cat.capitalize()
    
    return 'Geral'

@app.route('/estoque/<int:pid>/editar', methods=['GET', 'POST'])
@login_required
@requer_permissao('estoque')
def produto_editar(pid):
    db = get_db()
    produto = db.execute('SELECT * FROM produtos WHERE id = ?', (pid,)).fetchone()
    if not produto:
        flash('Produto não encontrado.', 'danger')
        return redirect(url_for('estoque'))
    if request.method == 'POST':
        nome       = request.form.get('nome', '').strip()
        codigo     = request.form.get('codigo', '').strip()
        quantidade = request.form.get('quantidade', 0)
        categoria  = request.form.get('categoria', '').strip()
        localizacao= request.form.get('localizacao', '').strip()
        preco      = request.form.get('preco', 0)
        db.execute(
            'UPDATE produtos SET nome=?, codigo=?, quantidade=?, categoria=?, localizacao=?, preco=? WHERE id=?',
            (nome, codigo, int(quantidade), categoria, localizacao, float(preco), pid)
        )
        db.commit()
        flash('Produto atualizado!', 'success')
        return redirect(url_for('estoque'))
    db.close()
    return render_template('produto_form.html', produto=produto)

@app.route('/estoque/<int:pid>/remover', methods=['POST'])
@login_required
@requer_cargo('gerente')
def produto_remover(pid):
    db = get_db()
    db.execute('DELETE FROM produtos WHERE id = ?', (pid,))
    db.commit()
    db.close()
    flash('Produto removido.', 'success')
    return redirect(url_for('estoque'))

@app.route('/estoque/<int:pid>/movimentar', methods=['POST'])
@login_required
@requer_permissao('movimentacoes')
def movimentar(pid):
    tipo       = request.form.get('tipo')       # 'entrada' ou 'saida'
    quantidade = int(request.form.get('quantidade', 0))
    observacao = request.form.get('observacao', '')
    if tipo not in ('entrada', 'saida') or quantidade <= 0:
        flash('Dados inválidos.', 'danger')
        return redirect(url_for('estoque'))
    db = get_db()
    produto = db.execute('SELECT * FROM produtos WHERE id = ?', (pid,)).fetchone()
    if tipo == 'saida' and produto['quantidade'] < quantidade:
        flash('Quantidade insuficiente em estoque.', 'danger')
        db.close()
        return redirect(url_for('estoque'))
    delta = quantidade if tipo == 'entrada' else -quantidade
    db.execute('UPDATE produtos SET quantidade = quantidade + ? WHERE id = ?', (delta, pid))
    db.execute(
        'INSERT INTO movimentacoes (produto_id, usuario_id, tipo, quantidade, observacao) VALUES (?,?,?,?,?)',
        (pid, current_user.id, tipo, quantidade, observacao)
    )
    db.commit()
    db.close()
    flash(f'{"Entrada" if tipo=="entrada" else "Saída"} registrada: {quantidade} unidades.', 'success')
    return redirect(url_for('estoque'))

# ── QR Code ───────────────────────────────────────────────────────────────────
@app.route('/qrcode')
@login_required
@requer_permissao('qrcode')
def qrcode_page():
    db       = get_db()
    produtos = db.execute('SELECT * FROM produtos ORDER BY nome').fetchall()
    qrcodes  = db.execute(
        'SELECT q.*, u.nome as criado_por FROM qrcodes q JOIN usuarios u ON u.id = q.usuario_id ORDER BY q.criado_em DESC'
    ).fetchall()
    db.close()
    
    selecionados = request.args.get('selecionados', '')
    selecionados_ids = [int(x) for x in selecionados.split(',') if x.isdigit()] if selecionados else []
    
    return render_template('qrcode.html', produtos=produtos, qrcodes=qrcodes, selecionados_ids=selecionados_ids)

@app.route('/qrcode/gerar', methods=['POST'])
@login_required
@requer_permissao('qrcode')
def gerar_qr():
    ids_raw = request.form.getlist('produto_ids')
    if not ids_raw:
        flash('Selecione ao menos um produto.', 'danger')
        return redirect(url_for('qrcode_page'))

    ids     = [int(i) for i in ids_raw]
    hash_id = str(uuid.uuid4()).replace('-', '')[:16].upper()

    db = get_db()
    produtos = db.execute(
        f'SELECT * FROM produtos WHERE id IN ({",".join("?" for _ in ids)})', ids
    ).fetchall()

    payload = json.dumps({
        'hash': hash_id,
        'produtos': [{'id': p['id'], 'nome': p['nome'], 'codigo': p['codigo']} for p in produtos],
        'gerado_em': datetime.now().isoformat(),
        'gerado_por': current_user.nome,
    })

    import qrcode as qrc
    from PIL import Image

    qr = qrc.QRCode(version=None, error_correction=qrc.constants.ERROR_CORRECT_H, box_size=25, border=4)
    qr.add_data(payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color='black', back_color='white').convert('RGB')
    img = img.resize((400, 400), Image.NEAREST)

    buf = io.BytesIO()
    img.save(buf, format='PNG')
    img_b64 = base64.b64encode(buf.getvalue()).decode()

    db.execute(
        'INSERT INTO qrcodes (hash, produto_ids, imagem_b64, usuario_id) VALUES (?,?,?,?)',
        (hash_id, json.dumps(ids), img_b64, current_user.id)
    )
    db.commit()
    db.close()

    flash(f'QR Code gerado com sucesso! Hash: {hash_id} — contém {len(ids)} produto(s).', 'success')
    return redirect(url_for('qrcode_page'))

@app.route('/qrcode/<hash_id>/deletar', methods=['POST'])
@login_required
@requer_permissao('qrcode')
def deletar_qr(hash_id):
    db = get_db()
    row = db.execute('SELECT usuario_id FROM qrcodes WHERE hash = ?', (hash_id,)).fetchone()
    if not row:
        db.close()
        flash('QR Code não encontrado.', 'danger')
        return redirect(url_for('qrcode_page'))
    
    # Verificar se o usuário pode deletar (só admin ou quem criou)
    if current_user.cargo != 'admin' and row['usuario_id'] != current_user.id:
        db.close()
        flash('Você não tem permissão para deletar este QR Code.', 'danger')
        return redirect(url_for('qrcode_page'))
    
    db.execute('DELETE FROM qrcodes WHERE hash = ?', (hash_id,))
    db.commit()
    db.close()
    flash('QR Code deletado com sucesso.', 'success')
    return redirect(url_for('qrcode_page'))

@app.route('/qrcode/<hash_id>/imagem')
@login_required
def qr_imagem(hash_id):
    db  = get_db()
    row = db.execute('SELECT imagem_b64 FROM qrcodes WHERE hash = ?', (hash_id,)).fetchone()
    db.close()
    if not row:
        return 'QR não encontrado', 404
    img_bytes = base64.b64decode(row['imagem_b64'])
    return send_file(io.BytesIO(img_bytes), mimetype='image/png',
                     download_name=f'qr_{hash_id}.png', as_attachment=True)

@app.route('/qrcode/<hash_id>/info')
@login_required
def qr_info(hash_id):
    db  = get_db()
    row = db.execute('SELECT * FROM qrcodes WHERE hash = ?', (hash_id,)).fetchone()
    if not row:
        db.close()
        return jsonify({'erro': 'QR não encontrado'}), 404
    ids      = json.loads(row['produto_ids'])
    produtos = db.execute(
        f'SELECT id, nome, codigo, quantidade FROM produtos WHERE id IN ({",".join("?" for _ in ids)})', ids
    ).fetchall()
    db.close()
    return jsonify({
        'hash': hash_id,
        'produtos': [dict(p) for p in produtos],
        'criado_em': row['criado_em'],
    })

# ── Usuários (admin) ──────────────────────────────────────────────────────────
@app.route('/usuarios')
@login_required
@requer_permissao('usuarios')
def usuarios():
    db   = get_db()
    usrs = db.execute('SELECT * FROM usuarios ORDER BY aprovado ASC, nome').fetchall()
    db.close()
    return render_template('usuarios.html', usuarios=usrs, cargos=CARGOS)

@app.route('/usuarios/<int:uid>/aprovar', methods=['POST'])
@login_required
@requer_permissao('usuarios')
def aprovar_usuario(uid):
    cargo = request.form.get('cargo', 'visitante')
    db    = get_db()
    db.execute('UPDATE usuarios SET aprovado=1, cargo=? WHERE id=?', (cargo, uid))
    db.commit()
    db.close()
    flash('Usuário aprovado!', 'success')
    return redirect(url_for('usuarios'))

@app.route('/usuarios/<int:uid>/cargo', methods=['POST'])
@login_required
@requer_permissao('usuarios')
def alterar_cargo(uid):
    cargo = request.form.get('cargo')
    if cargo not in CARGOS:
        flash('Cargo inválido.', 'danger')
    else:
        db = get_db()
        db.execute('UPDATE usuarios SET cargo=? WHERE id=?', (cargo, uid))
        db.commit()
        db.close()
        flash('Cargo atualizado!', 'success')
    return redirect(url_for('usuarios'))

@app.route('/usuarios/<int:uid>/toggle', methods=['POST'])
@login_required
@requer_permissao('usuarios')
def toggle_usuario(uid):
    if uid == current_user.id:
        flash('Você não pode desativar sua própria conta.', 'danger')
        return redirect(url_for('usuarios'))
    db   = get_db()
    usr  = db.execute('SELECT ativo FROM usuarios WHERE id=?', (uid,)).fetchone()
    novo = 0 if usr['ativo'] else 1
    db.execute('UPDATE usuarios SET ativo=? WHERE id=?', (novo, uid))
    db.commit()
    db.close()
    flash('Status do usuário atualizado.', 'success')
    return redirect(url_for('usuarios'))

@app.route('/usuarios/<int:uid>/remover', methods=['POST'])
@login_required
@requer_cargo('admin')
def remover_usuario(uid):
    if uid == current_user.id:
        flash('Você não pode remover sua própria conta.', 'danger')
        return redirect(url_for('usuarios'))
    db = get_db()
    db.execute('DELETE FROM usuarios WHERE id=?', (uid,))
    db.commit()
    db.close()
    flash('Usuário removido.', 'success')
    return redirect(url_for('usuarios'))

# ── Relatórios ────────────────────────────────────────────────────────────────
@app.route('/relatorios')
@login_required
@requer_permissao('relatorios')
def relatorios():
    db = get_db()
    movs = db.execute(
        '''SELECT m.*, p.nome as prod_nome, p.codigo, u.nome as user_nome
           FROM movimentacoes m
           JOIN produtos p ON p.id = m.produto_id
           JOIN usuarios u ON u.id = m.usuario_id
           ORDER BY m.data DESC LIMIT 100'''
    ).fetchall()
    total_entrada = db.execute("SELECT COALESCE(SUM(quantidade),0) as t FROM movimentacoes WHERE tipo='entrada'").fetchone()['t']
    total_saida   = db.execute("SELECT COALESCE(SUM(quantidade),0) as t FROM movimentacoes WHERE tipo='saida'").fetchone()['t']
    db.close()
    return render_template('relatorios.html', movs=movs,
                           total_entrada=total_entrada, total_saida=total_saida)

# ── API JSON (para leitura de QR via scanner externo) ─────────────────────────
@app.route('/api/qr/<hash_id>')
def api_qr(hash_id):
    db  = get_db()
    row = db.execute('SELECT * FROM qrcodes WHERE hash = ?', (hash_id,)).fetchone()
    if not row:
        db.close()
        return jsonify({'ok': False, 'erro': 'QR não encontrado'}), 404
    ids      = json.loads(row['produto_ids'])
    produtos = db.execute(
        f'SELECT id, nome, codigo, quantidade, categoria, localizacao FROM produtos WHERE id IN ({",".join("?" for _ in ids)})', ids
    ).fetchall()
    db.close()
    return jsonify({'ok': True, 'hash': hash_id, 'produtos': [dict(p) for p in produtos]})

if __name__ == '__main__':
    app.run(debug=True, port=5000)

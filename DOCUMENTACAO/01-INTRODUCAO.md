# 🏭 Sistema de Gestão de Estoque com Código de Barras

## 📋 Introdução

Este projeto é um **sistema web completo para controle de estoque** desenvolvido em Python com Flask. O sistema foi criado para gerenciar produtos, movimentações, usuários e gerar códigos de barras Code128 para identificação rápida de itens.

### 🎯 Objetivo Principal
Criar uma solução simples, eficiente e acessível para pequenas e médias empresas gerenciarem seu estoque através de uma interface web intuitiva com geração de códigos de barras.

### ✨ Características Principais
- ✅ Autenticação de usuários com sistema de aprovação
- ✅ Geração de códigos de barras Code128
- ✅ Cadastro e gerenciamento de produtos
- ✅ Controle de movimentações (entrada/saída)
- ✅ Relatórios e exportação para Excel
- ✅ Sistema de permissões (admin)
- ✅ Alteração de senha pelos usuários
- ✅ Dashboard com resumo do estoque
- ✅ Interface responsiva e moderna

---

## 🛠️ Stack Tecnológico

### Backend
- **Python 3.8+** - Linguagem de programação
- **Flask 2.x** - Framework web leve
- **SQLite3** - Banco de dados
- **Flask-Login** - Gerenciamento de sessões
- **Werkzeug** - Segurança (hash de senhas)

### Frontend
- **HTML5** - Estrutura
- **CSS3** - Estilos (design customizado)
- **Jinja2** - Template engine
- **Google Fonts** - Tipografia

### Bibliotecas Específicas
- **python-barcode** - Geração de Code128
- **Pillow** - Processamento de imagens
- **pandas** - Manipulação de dados
- **openpyxl** - Exportação Excel

### Infraestrutura
- **Virtualenv** - Isolamento de ambiente Python
- **Windows PowerShell** - Scripts de automação

---

## 📁 Estrutura do Projeto

```
Projeto-jota/
├── DOCUMENTACAO/              # 📚 Documentação completa
│   ├── 01-INTRODUCAO.md
│   ├── 02-ARQUITETURA.md
│   ├── 03-FERRAMENTAS.md
│   ├── 04-PASSO-A-PASSO.md
│   ├── 05-SETUP.md
│   ├── 06-MIGRACAO-DJANGO.md
│   └── README.md
├── main.py/                   # 🐍 Código Python
│   ├── app.py                # Aplicação Flask principal
│   ├── init_db.py            # Inicialização do banco
│   ├── setup.sh
│   └── instance/             # Dados persistentes
│       └── estoque.db        # Banco de dados SQLite
├── template/                  # 🎨 Templates HTML
│   ├── base.html            # Layout base
│   ├── login.html           # Página de login
│   ├── dashboard.html       # Painel principal
│   ├── estoque.html         # Gestão de produtos
│   ├── qrcode.html          # Geração de códigos
│   ├── usuarios.html        # Gestão de usuários
│   ├── perfil.html          # Alteração de senha
│   ├── relatorios.html      # Relatórios
│   └── ...
├── requirements.txt           # Dependências Python
├── setup.ps1                 # Script de setup Windows
├── run.ps1                   # Script para executar
├── manage.py                 # Management CLI
└── README.md                 # Instruções rápidas
```

---

## 🚀 Quick Start

### Pré-requisitos
- Python 3.8+
- Windows/Linux/Mac
- Git (opcional)

### Instalação Rápida (3 passos)

#### 1️⃣ Clonar/Copiar o Projeto
```bash
git clone <repo-url>
cd Projeto-jota
```

#### 2️⃣ Executar Setup
```powershell
# Windows
.\setup.ps1

# Linux/Mac
bash setup.sh
```

#### 3️⃣ Iniciar o Servidor
```powershell
# Windows
.\run.ps1

# Linux/Mac
source venv/bin/activate
python main.py/app.py
```

Acesse: `http://localhost:5000`

### 🔑 Credenciais Padrão
- **Email:** `admin@estoque.com`
- **Senha:** `admin123`

---

## 📚 Documentação Completa

Para mais detalhes, consulte:

1. **[02-ARQUITETURA.md](02-ARQUITETURA.md)** - Arquitetura detalhada do sistema
2. **[03-FERRAMENTAS.md](03-FERRAMENTAS.md)** - Explicação de cada ferramenta
3. **[04-PASSO-A-PASSO.md](04-PASSO-A-PASSO.md)** - Como foi desenvolvido
4. **[05-SETUP.md](05-SETUP.md)** - Guia de instalação completo
5. **[06-MIGRACAO-DJANGO.md](06-MIGRACAO-DJANGO.md)** - Migração para Django

---

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique o arquivo `README.md` na raiz
2. Consulte a documentação específica
3. Verifique o arquivo `requirements.txt`

---

**Desenvolvido com ❤️ em Python**

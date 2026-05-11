#!/bin/bash
echo "=== Estoque QR — Setup ==="
python3 -m venv venv
source venv/bin/activate
pip install flask flask-login werkzeug qrcode pillow
python3 init_db.py
echo ""
echo "=== Tudo pronto! ==="
echo "Execute: source venv/bin/activate && python app.py"
echo "Acesse:  http://localhost:5000"
echo ""
echo "Login inicial de admin:"
echo "  Email: admin@estoque.com"
echo "  Senha: admin123"

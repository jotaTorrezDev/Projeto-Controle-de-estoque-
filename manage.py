import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
APP_DIR = ROOT / 'main.py'
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

try:
    from app import app
except Exception as exc:
    raise SystemExit(f"Erro ao importar o aplicativo Flask: {exc}")


def runserver(addrport='127.0.0.1:5000'):
    if ':' in addrport:
        host, port = addrport.split(':', 1)
        port = int(port)
    else:
        host = addrport
        port = 5000
    app.run(debug=True, host=host, port=port)


def main():
    parser = argparse.ArgumentParser(description='Gerenciador de execução do EstoqueQR')
    parser.add_argument('command', nargs='?', default='runserver', help='Comando para executar (default: runserver)')
    parser.add_argument('addrport', nargs='?', default='127.0.0.1:5000', help='Endereço e porta (default: 127.0.0.1:5000)')
    args = parser.parse_args()

    if args.command == 'runserver':
        runserver(args.addrport)
    else:
        parser.error(f'Comando desconhecido: {args.command}')


if __name__ == '__main__':
    main()

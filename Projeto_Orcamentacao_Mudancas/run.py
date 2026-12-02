"""Ponto de entrada da aplicação.

Executar com:  python run.py
Arranca o servidor e abre automaticamente o browser em http://127.0.0.1:5000
(a porta pode ser alterada com a variável de ambiente PORT).
"""
import os
import threading
import webbrowser

from app import create_app

app = create_app()


def abrir_browser(url):
    """Abre o browser com um pequeno atraso, para dar tempo ao servidor de arrancar."""
    threading.Timer(1.2, lambda: webbrowser.open(url)).start()


if __name__ == "__main__":
    porta = int(os.environ.get("PORT", "5000"))
    url = f"http://127.0.0.1:{porta}"

    # Com o modo debug, o Flask arranca dois processos (o "reloader" e o servidor).
    # Só abrimos o browser no processo principal, para não abrir duas janelas.
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        print("=" * 60)
        print(f"  Aplicação a correr em: {url}")
        print("  Mantenha esta janela aberta. Ctrl+C para parar.")
        print("=" * 60)
        if os.environ.get("NO_BROWSER") != "1":
            abrir_browser(url)

    app.run(host="127.0.0.1", port=porta, debug=True)

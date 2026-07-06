# run.py
import subprocess
import sys
import time

print("⚡ Iniciando o Sistema Integrado (Flask + Streamlit)...")

# Alterado de site_real.py para sisteminha.py
processo_streamlit = subprocess.Popen(
    [
        sys.executable, "-m", "streamlit", "run", "sisteminha.py",
        "--server.headless", "true",
        "--server.address", "127.0.0.1",
        "--server.port", "8501"
    ]
)

print("⏳ Aguardando o servidor do Streamlit inicializar...")
time.sleep(4) 

print("🚀 Iniciando o servidor do Flask na porta 5000...")
try:
    subprocess.run([sys.executable, "app.py"])
except KeyboardInterrupt:
    print("\n🛑 Desligando os servidores...")
finally:
    # Garante que o processo do Streamlit seja encerrado ao fechar o terminal
    processo_streamlit.terminate()
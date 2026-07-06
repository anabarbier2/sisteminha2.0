import datetime
from flask import Flask, render_template, request, redirect, url_for, session
import jwt
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "Ultra200@"

# CHAVE SECRETA DO JWT: Deve ser idêntica à do Streamlit
SECRET_KEY = "Ultra300@"

# URL local ajustada para o IP correto do Streamlit
STREAMLIT_URL = "http://127.0.0.1:8501/"

def get_db():
    conn = sqlite3.connect("banco.db")
    return conn

def criar_tabela():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

criar_tabela()

def gerar_token_streamlit(username):
    expiracao = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=30)
    payload = {"user": username, "exp": expiracao}
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

@app.route("/")
def home():
    if "usuario" in session:
        token = gerar_token_streamlit(session["usuario"])
        return redirect(f"{STREAMLIT_URL}?token={token}")
    return redirect(url_for("login"))

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        usuario = request.form.get("usuario")
        senha = request.form.get("senha")
        if not usuario or not senha:
            return render_template("cadastro.html", erro="Campos vazios")
        
        senha_hash = generate_password_hash(senha)
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO usuarios (usuario, senha) VALUES (?, ?)", (usuario, senha_hash))
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except Exception:
            return render_template("cadastro.html", erro="Usuário já existe")
    return render_template("cadastro.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    erro = None
    if request.method == "POST":
        usuario = request.form.get("usuario")
        senha = request.form.get("senha")

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT senha FROM usuarios WHERE usuario = ?", (usuario,))
        resultado = cursor.fetchone()
        conn.close()

        if resultado and check_password_hash(resultado[0], senha):
            session["usuario"] = usuario
            token = gerar_token_streamlit(usuario)
            # Redireciona direto para o Streamlit local usando IP estável
            return redirect(f"{STREAMLIT_URL}?token={token}")
        else:
            erro = "Login inválido"
    return render_template("login.html", erro=erro)

@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=False, port=5000)
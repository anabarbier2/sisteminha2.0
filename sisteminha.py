import datetime
import jwt
import pandas as pd
import streamlit as st

# CONFIGURAÇÃO DE SEGURANÇA (MISTURA COM FLASK)
SECRET_KEY = "Ultra300@"
# Aponta estritamente para a página de login do seu Flask local
FLASK_LOGIN_URL = "http://127.0.0.1:5000/login"  

# Inicializa o estado de autenticação se não existir
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False
    st.session_state.usuario = None

# Captura os parâmetros da URL (?token=...)
query_params = st.query_params

# Se o usuário não estiver autenticado na sessão atual, tenta autenticar via URL
if not st.session_state.autenticado:
    if "token" in query_params:
        token = query_params["token"]
        try:
            # Valida e decodifica o token usando a chave secreta
            dados_token = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])

            # Se o token for válido, salva as informações na sessão do Streamlit
            st.session_state.autenticado = True
            st.session_state.usuario = dados_token.get("user")

            # Limpa o token da URL e atualiza a página para consolidar a sessão firme e limpa
            st.query_params.clear()
            st.rerun()

        except jwt.ExpiredSignatureError:
            st.error("❌ Sua sessão expirou. Por favor, faça login novamente.")
            st.markdown(f"[➡️ Clique aqui para ir para a página de login]({FLASK_LOGIN_URL})")
            st.stop()
        except jwt.InvalidTokenError:
            st.error("❌ Token de segurança inválido ou corrompido.")
            st.markdown(f"[➡️ Clique aqui para ir para a página de login]({FLASK_LOGIN_URL})")
            st.stop()
    else:
        # Se tentar acessar o Streamlit diretamente sem token na URL
        st.warning("⚠️ Acesso negado. Você precisa fazer login primeiro.")
        st.markdown(f"[➡️ Clique aqui para ir para a página de login]({FLASK_LOGIN_URL})")
        st.stop()

# --- A PARTIR DAQUI A PÁGINA SÓ CARREGA SE ESTIVER AUTENTICADO ---

st.set_page_config(page_title="Relatório de Reprovações", layout="wide")

# Mensagem sutil no topo indicando o usuário logado
st.sidebar.markdown(f"👤 Conectado como: **{st.session_state.usuario}**")
if st.sidebar.button("Log out / Sair"):
    st.session_state.autenticado = False
    st.session_state.usuario = None
    st.markdown(f'<meta http-equiv="refresh" content="0;URL=\'{FLASK_LOGIN_URL}\'">', unsafe_allow_html=True)
    st.stop()

st.title("📊 Relatório Interativo de Reprovações")

# Lê os dados
df = pd.read_csv("trypa5.csv", sep=",")
reprovados = df[df["Situacao"] == "Reprovacao"]

st.markdown("### 📌 Filtros interativos")

# Filtro por curso
cursos_disponiveis = sorted(reprovados["Curso"].dropna().unique())
curso_selecionado = st.selectbox(
    "🎓 Filtrar por curso", ["Todos"] + cursos_disponiveis
)

# Aplica o filtro se necessário
if curso_selecionado != "Todos":
    reprovados = reprovados[reprovados["Curso"] == curso_selecionado]

semestres = sorted(reprovados["Semestre"].dropna().unique())
semestre_selecionado = st.selectbox(
    "📆 Filtrar por semestre", ["Todos"] + semestres
)
if semestre_selecionado != "Todos":
    reprovados = reprovados[reprovados["Semestre"] == semestre_selecionado]


col1, col2 = st.columns(2)

# 🔍 Por aluno
with col1:
    st.subheader("👨‍🎓 Buscar por aluno")
    lista_alunos = sorted(reprovados["Estudante"].dropna().unique())
    
    if lista_alunos:
        aluno_escolhido = st.selectbox("Escolha um aluno", lista_alunos)
        if aluno_escolhido:
            dados_aluno = reprovados[reprovados["Estudante"] == aluno_escolhido][
                ["Curso", "Semestre", "Unidade Curricular Pendente", "Situacao"]
            ]
            st.write(f"Reprovações de **{aluno_escolhido}**:")
            st.dataframe(dados_aluno)
    else:
        st.info("Nenhum estudante encontrado com os filtros selecionados.")

# 🔍 Por disciplina
with col2:
    st.subheader("📚 Buscar por disciplina")
    lista_disciplinas = sorted(
        reprovados["Unidade Curricular Pendente"].dropna().unique()
    )
    
    if lista_disciplinas:
        disciplina_escolhida = st.selectbox(
            "Escolha uma disciplina", lista_disciplinas
        )
        if disciplina_escolhida:
            dados_disciplina = reprovados[
                reprovados["Unidade Curricular Pendente"] == disciplina_escolhida
            ][["Curso", "Estudante", "Semestre", "Situacao"]]
            st.write(f"Alunos reprovados em **{disciplina_escolhida}**:")
            st.dataframe(dados_disciplina)
    else:
        st.info("Nenhuma disciplina encontrada com os filtros selecionados.")

# 🔢 Estatísticas adicionais
st.markdown("---")
st.subheader("📈 Estatísticas gerais de reprovações")

col3, col4 = st.columns(2)

# 📉 Disciplinas com mais reprovações
with col3:
    st.markdown("#### 📌 Disciplinas com mais reprovações")
    if not reprovados.empty:
        reprovacoes_disc = (
            reprovados["Unidade Curricular Pendente"]
            .value_counts()
            .reset_index()
        )
        reprovacoes_disc.columns = ["Disciplina", "Reprovações"]
        st.dataframe(reprovacoes_disc)
    else:
        st.write("Sem dados disponíveis.")

# 📉 Alunos com mais reprovações
with col4:
    st.markdown("#### 📌 Alunos com mais reprovações")
    if not reprovados.empty:
        reprovacoes_alunos = (
            reprovados["Estudante"].value_counts().reset_index()
        )
        reprovacoes_alunos.columns = ["Estudante", "Reprovações"]
        st.dataframe(reprovacoes_alunos)
    else:
        st.write("Sem dados disponíveis.")


# 📥 Exportação dos dados
st.markdown("---")
st.subheader("📥 Exportar dados completos")

col5, col6 = st.columns(2)

with col5:
    csv_alunos = reprovados[
        ["Estudante", "Unidade Curricular Pendente", "Situacao", "Semestre"]
    ]
    csv_bytes_alunos = csv_alunos.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Baixar relatório por aluno",
        data=csv_bytes_alunos,
        file_name="reprovacoes_por_aluno.csv",
        mime="text/csv",
    )

with col6:
    csv_disciplinas = reprovados[
        ["Unidade Curricular Pendente", "Estudante", "Situacao", "Semestre"]
    ]
    csv_bytes_disciplinas = csv_disciplinas.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Baixar relatório por disciplina",
        data=csv_bytes_disciplinas,
        file_name="reprovacoes_por_disciplina.csv",
        mime="text/csv",
    )
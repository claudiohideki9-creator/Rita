import streamlit as st
import sqlite3
import csv
import json
from datetime import datetime
from difflib import get_close_matches

st.set_page_config(page_title="RITA Bot", layout="wide")

# =========================
# CSS
# =========================
st.markdown("""
<style>
.stApp {background-color: #20242b;}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

.main-box {
    max-width: 850px;
    margin: 40px auto;
    background-color: #2b3038;
    padding: 35px;
    border-radius: 18px;
}

.titulo {
    text-align: center;
    font-size: 28px;
    font-weight: bold;
    color: white;
}

.subtitulo {
    text-align: center;
    color: #cbd5e1;
    margin-bottom: 20px;
}

.stTextInput input {
    background: white !important;
    color: black !important;
    border-radius: 10px;
}

.stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 10px;
    width: 100%;
}

.bot-msg {
    background: #475569;
    color: white;
    padding: 12px;
    border-radius: 12px;
    margin: 10px 0;
    max-width: 70%;
}

.user-msg {
    background: #dc2626;
    color: white;
    padding: 12px;
    border-radius: 12px;
    margin: 10px 0 10px auto;
    max-width: 70%;
}

.hora {
    font-size: 10px;
    opacity: 0.7;
    text-align: right;
}
</style>
""", unsafe_allow_html=True)

# =========================
# BANCO
# =========================
def conectar():
    return sqlite3.connect("dados.db", check_same_thread=False)

def buscar_cliente(cpf, senha):
    con = conectar()
    cur = con.cursor()

    cur.execute("""
        SELECT cpf, nome, senha, fatura, limite, data_vencimento
        FROM clientes
        WHERE cpf = ? AND senha = ?
    """, (cpf, senha))

    cliente = cur.fetchone()
    con.close()
    return cliente


# =========================
# IA SIMPLES (CSV + JSON)
# =========================
def carregar_perguntas():
    dados = {}
    with open("perguntas.csv", encoding="utf-8") as f:
        reader = csv.reader(f)
        for linha in reader:
            if len(linha) >= 2:
                dados[linha[0].lower()] = linha[1].lower()
    return dados


def carregar_respostas():
    with open("respostas.json", encoding="utf-8") as f:
        return json.load(f)


def responder(pergunta, cliente):
    pergunta = pergunta.lower()

    perguntas = carregar_perguntas()
    respostas = carregar_respostas()

    lista = list(perguntas.keys())

    match = get_close_matches(pergunta, lista, n=1, cutoff=0.4)

    if match:
        intencao = perguntas[match[0]]
        resposta = respostas.get(intencao, "Sem resposta cadastrada.")

        # PERSONALIZAÇÃO COM DADOS DO CLIENTE
        cpf, nome, senha, fatura, limite, vencimento = cliente

        if intencao == "fatura":
            return f"{nome}, sua fatura atual é R$ {fatura:.2f}"

        elif intencao == "limite":
            return f"{nome}, seu limite disponível é R$ {limite:.2f}"

        elif intencao == "vencimento":
            return f"{nome}, sua fatura vence em {vencimento}"

        return resposta

    return "Não entendi. Tente perguntar de outra forma."


# =========================
# SESSION
# =========================
if "logado" not in st.session_state:
    st.session_state.logado = False

if "cliente" not in st.session_state:
    st.session_state.cliente = None

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []


# =========================
# LOGIN
# =========================
if not st.session_state.logado:

    st.markdown("""
    <div class="main-box">
        <div class="titulo">RITA - Assistente Virtual</div>
        <div class="subtitulo">Login do cliente</div>
    </div>
    """, unsafe_allow_html=True)

    cpf = st.text_input("CPF")
    senha = st.text_input("Senha", type="password")

    if st.button("Entrar"):
        cliente = buscar_cliente(cpf, senha)

        if cliente:
            st.session_state.logado = True
            st.session_state.cliente = cliente
            st.session_state.mensagens = [{
                "tipo": "bot",
                "texto": f"Olá, {cliente[1]}! No que posso te ajudar?",
                "hora": datetime.now().strftime("%H:%M")
            }]
            st.rerun()
        else:
            st.error("CPF ou senha inválidos.")


# =========================
# CHAT
# =========================
else:
    cliente = st.session_state.cliente

    st.markdown("""
    <div class="main-box">
        <div class="titulo">RITA - Assistente Virtual</div>
        <div class="subtitulo">Atendimento virtual</div>
    </div>
    """, unsafe_allow_html=True)

    # mensagens
    for msg in st.session_state.mensagens:
        classe = "user-msg" if msg["tipo"] == "user" else "bot-msg"

        st.markdown(f"""
        <div class="{classe}">
            {msg["texto"]}
            <div class="hora">{msg["hora"]}</div>
        </div>
        """, unsafe_allow_html=True)

    # input
    pergunta = st.chat_input("Digite sua pergunta...")

    if pergunta:
        hora = datetime.now().strftime("%H:%M")

        st.session_state.mensagens.append({
            "tipo": "user",
            "texto": pergunta,
            "hora": hora
        })

        resposta = responder(pergunta, cliente)

        st.session_state.mensagens.append({
            "tipo": "bot",
            "texto": resposta,
            "hora": hora
        })

        st.rerun()

    # botão embaixo
    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("Limpar conversa"):
        st.session_state.mensagens = [{
            "tipo": "bot",
            "texto": f"Olá, {cliente[1]}! No que posso te ajudar?",
            "hora": datetime.now().strftime("%H:%M")
        }]
        st.rerun()
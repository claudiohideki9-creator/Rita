import streamlit as st
import sqlite3
import json
import csv


# ==========================================
# CONFIGURAÇÃO DA PÁGINA
# ==========================================
st.set_page_config(page_title="Chatbot Cartão", layout="wide")


# ==========================================
# BANCO DE DADOS
# ==========================================
def conectar():
    return sqlite3.connect("dados.db", check_same_thread=False)


def criar_tabela():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cpf TEXT NOT NULL UNIQUE,
            nome TEXT NOT NULL,
            senha TEXT NOT NULL,
            fatura REAL NOT NULL,
            limite REAL NOT NULL,
            data_vencimento TEXT NOT NULL
        )
    """)

    conexao.commit()
    conexao.close()


def cpf_valido(cpf):
    return cpf.isdigit() and len(cpf) == 11


def listar_clientes():
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT id, cpf, nome, fatura, limite, data_vencimento FROM clientes")
    dados = cursor.fetchall()
    conexao.close()
    return dados


def adicionar_cliente(cpf, nome, senha, fatura, limite, data_vencimento):
    conexao = conectar()
    cursor = conexao.cursor()

    try:
        cursor.execute("""
            INSERT INTO clientes (cpf, nome, senha, fatura, limite, data_vencimento)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (cpf, nome, senha, fatura, limite, data_vencimento))
        conexao.commit()
        return True, "✅ Cliente cadastrado com sucesso!"
    except sqlite3.IntegrityError:
        return False, "❌ CPF já cadastrado."
    finally:
        conexao.close()


def buscar_cliente_por_cpf(cpf):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT cpf, nome, senha, fatura, limite, data_vencimento
        FROM clientes
        WHERE cpf = ?
    """, (cpf,))

    cliente = cursor.fetchone()
    conexao.close()
    return cliente


# ==========================================
# ARQUIVOS DO CHATBOT
# ==========================================
def carregar_respostas():
    with open("respostas.json", "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def carregar_perguntas_csv():
    perguntas = []
    try:
        with open("perguntas.csv", "r", encoding="utf-8") as arquivo:
            leitor = csv.reader(arquivo)
            next(leitor, None)
            for linha in leitor:
                if len(linha) >= 2:
                    perguntas.append((linha[0], linha[1]))
    except FileNotFoundError:
        pass
    return perguntas


def identificar_categoria(pergunta):
    pergunta = pergunta.lower()

    regras = {
        "limite": [
            "limite", "disponível", "disponivel",
            "quanto posso gastar", "quanto tenho de limite"
        ],
        "fatura": [
            "fatura", "boleto", "segunda via",
            "valor da fatura", "conta do cartão"
        ],
        "vencimento": [
            "vence", "vencimento", "prazo",
            "data de pagamento", "quando pagar"
        ],
        "bloqueio": [
            "bloquear", "bloqueio", "roubado",
            "furtado", "sumiu", "travar cartão"
        ],
        "desbloqueio": [
            "desbloquear", "desbloqueio", "ativar",
            "liberar cartão", "reativar"
        ],
        "parcelamento": [
            "parcelar", "parcelamento",
            "dividir fatura", "renegociar"
        ],
        "cancelamento": [
            "cancelar", "cancelamento",
            "encerrar cartão", "fechar cartão"
        ],
        "senha": [
            "senha", "esqueci minha senha",
            "redefinir senha", "nova senha",
            "recuperar acesso"
        ]
    }

    for categoria, palavras in regras.items():
        for palavra in palavras:
            if palavra in pergunta:
                return categoria

    return None


# ==========================================
# INICIALIZAÇÃO
# ==========================================
criar_tabela()

if "cliente_logado" not in st.session_state:
    st.session_state.cliente_logado = None

if "historico" not in st.session_state:
    st.session_state.historico = []

respostas = carregar_respostas()
perguntas_treinamento = carregar_perguntas_csv()


# ==========================================
# TOPO
# ==========================================
st.title("💳 Chatbot de Cartão de Crédito")
st.caption("Sistema com cadastro de clientes, login com CPF e senha, consultas e chatbot.")

st.subheader("Login do cliente")

col1, col2, col3 = st.columns([2, 2, 1])

with col1:
    cpf_login = st.text_input("Digite seu CPF", key="cpf_login")

with col2:
    senha_login = st.text_input("Digite sua senha", type="password", key="senha_login")

with col3:
    st.write("")
    st.write("")
    if st.button("Entrar"):
        if not cpf_valido(cpf_login.strip()):
            st.error("Digite um CPF válido com 11 números.")
        elif not senha_login.strip():
            st.error("Digite sua senha.")
        else:
            cliente = buscar_cliente_por_cpf(cpf_login.strip())

            if cliente:
                cpf_db, nome, senha_db, fatura, limite, data_vencimento = cliente

                if senha_login == senha_db:
                    st.session_state.cliente_logado = {
                        "cpf": cpf_db,
                        "nome": nome,
                        "fatura": fatura,
                        "limite": limite,
                        "data_vencimento": data_vencimento
                    }
                    st.success(f"✅ Bem-vindo, {nome}!")
                else:
                    st.error("❌ Senha incorreta.")
            else:
                st.error("❌ CPF não encontrado.")

if st.button("Sair da conta"):
    st.session_state.cliente_logado = None
    st.success("Cliente removido da sessão.")

if st.session_state.cliente_logado is not None:
    cliente = st.session_state.cliente_logado
    st.info(
        f"👤 Cliente atual: {cliente['nome']} | "
        f"CPF: {cliente['cpf']} | "
        f"Fatura: R$ {cliente['fatura']:.2f} | "
        f"Limite: R$ {cliente['limite']:.2f} | "
        f"Vencimento: {cliente['data_vencimento']}"
    )
else:
    st.warning("Nenhum cliente identificado no momento.")


# ==========================================
# ABAS
# ==========================================
aba1, aba2, aba3, aba4 = st.tabs([
    "👥 Clientes",
    "➕ Adicionar Cliente",
    "🤖 Chatbot",
    "📚 Base do Projeto"
])


# ==========================================
# ABA 1 - CLIENTES
# ==========================================
with aba1:
    st.subheader("Clientes cadastrados")

    clientes = listar_clientes()

    if not clientes:
        st.warning("Nenhum cliente cadastrado.")
    else:
        dados_tabela = []
        for cliente in clientes:
            dados_tabela.append({
                "ID": cliente[0],
                "CPF": cliente[1],
                "Nome": cliente[2],
                "Fatura": f"R$ {cliente[3]:.2f}",
                "Limite": f"R$ {cliente[4]:.2f}",
                "Vencimento": cliente[5]
            })

        st.dataframe(dados_tabela, width="stretch")


# ==========================================
# ABA 2 - ADICIONAR CLIENTE
# ==========================================
with aba2:
    st.subheader("Cadastrar novo cliente")

    cpf = st.text_input("CPF (11 dígitos)", key="novo_cpf")
    nome = st.text_input("Nome", key="novo_nome")
    senha = st.text_input("Senha", type="password", key="nova_senha")
    fatura = st.number_input("Valor da fatura", min_value=0.0, step=0.01, key="nova_fatura")
    limite = st.number_input("Limite", min_value=0.0, step=0.01, key="novo_limite")
    data_vencimento = st.text_input("Data de vencimento (YYYY-MM-DD)", key="nova_data")

    if st.button("Cadastrar cliente"):
        if not cpf_valido(cpf.strip()):
            st.error("❌ CPF inválido. Digite 11 números.")
        elif not nome.strip():
            st.error("❌ O nome não pode ficar vazio.")
        elif not senha.strip():
            st.error("❌ A senha não pode ficar vazia.")
        elif not data_vencimento.strip():
            st.error("❌ A data de vencimento não pode ficar vazia.")
        else:
            sucesso, mensagem = adicionar_cliente(
                cpf.strip(),
                nome.strip(),
                senha.strip(),
                float(fatura),
                float(limite),
                data_vencimento.strip()
            )

            if sucesso:
                st.success(mensagem)
            else:
                st.error(mensagem)


# ==========================================
# ABA 3 - CHATBOT
# ==========================================
with aba3:
    st.subheader("Converse com o chatbot")

    pergunta = st.text_input("Digite sua pergunta", key="pergunta_chat")

    if st.button("Enviar pergunta"):
        categoria = identificar_categoria(pergunta)

        if not pergunta.strip():
            st.warning("Digite uma pergunta.")
        elif categoria is None:
            resposta_final = "Desculpe, não entendi sua solicitação. Pode reformular a pergunta?"
            st.warning(resposta_final)
            st.session_state.historico.append(("Você", pergunta))
            st.session_state.historico.append(("Chatbot", resposta_final))
        else:
            st.info(f"Categoria identificada: {categoria}")

            if categoria in ["fatura", "limite", "vencimento"]:
                if st.session_state.cliente_logado is None:
                    resposta_final = "Antes da consulta, faça login com CPF e senha no topo da página."
                    st.error(resposta_final)
                else:
                    cliente = st.session_state.cliente_logado
                    nome = cliente["nome"]

                    if categoria == "fatura":
                        resposta_final = f"Olá, {nome}. Sua fatura atual é de R$ {cliente['fatura']:.2f}"
                        st.success(resposta_final)

                    elif categoria == "limite":
                        resposta_final = f"Olá, {nome}. Seu limite disponível cadastrado é de R$ {cliente['limite']:.2f}"
                        st.success(resposta_final)

                    elif categoria == "vencimento":
                        resposta_final = f"Olá, {nome}. A data de vencimento da sua fatura é {cliente['data_vencimento']}"
                        st.success(resposta_final)

            else:
                resposta_final = respostas.get(
                    categoria,
                    "Desculpe, não encontrei uma resposta para essa solicitação."
                )
                st.success(resposta_final)

            st.session_state.historico.append(("Você", pergunta))
            st.session_state.historico.append(("Chatbot", resposta_final))

    st.markdown("---")
    st.subheader("Histórico da conversa")

    if not st.session_state.historico:
        st.write("Nenhuma conversa ainda.")
    else:
        for autor, mensagem in st.session_state.historico:
            if autor == "Você":
                st.markdown(f"**Você:** {mensagem}")
            else:
                st.markdown(f"**Chatbot:** {mensagem}")

    if st.button("Limpar histórico"):
        st.session_state.historico = []
        st.success("Histórico limpo com sucesso.")


# ==========================================
# ABA 4 - BASE DO PROJETO
# ==========================================
with aba4:
    st.subheader("Respostas do JSON")

    for categoria, resposta in respostas.items():
        st.markdown(f"**{categoria}**: {resposta}")

    st.markdown("---")
    st.subheader("Perguntas de treinamento do CSV")

    if not perguntas_treinamento:
        st.warning("Nenhuma pergunta encontrada no CSV.")
    else:
        for frase, categoria in perguntas_treinamento:
            st.markdown(f"- **{categoria}** → {frase}")
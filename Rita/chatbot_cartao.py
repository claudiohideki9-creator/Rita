import sqlite3
import json


# ==========================================
# 1. BANCO DE DADOS
# ==========================================
def conectar():
    return sqlite3.connect("dados.db")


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


def adicionar_cliente():
    print("\n📌 Cadastro de novo cliente")

    cpf = input("CPF (11 dígitos): ").strip()
    if not cpf_valido(cpf):
        print("❌ CPF inválido. Digite apenas 11 números.")
        return

    nome = input("Nome: ").strip()
    if not nome:
        print("❌ Nome não pode ficar vazio.")
        return

    senha = input("Senha: ").strip()
    if not senha:
        print("❌ A senha não pode ficar vazia.")
        return

    try:
        fatura = float(input("Valor da fatura: ").strip())
        limite = float(input("Limite: ").strip())
    except ValueError:
        print("❌ Fatura e limite precisam ser números.")
        return

    data_vencimento = input("Data de vencimento (YYYY-MM-DD): ").strip()
    if not data_vencimento:
        print("❌ A data de vencimento não pode ficar vazia.")
        return

    conexao = conectar()
    cursor = conexao.cursor()

    try:
        cursor.execute("""
            INSERT INTO clientes (cpf, nome, senha, fatura, limite, data_vencimento)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (cpf, nome, senha, fatura, limite, data_vencimento))

        conexao.commit()
        print("✅ Cliente adicionado com sucesso!")

    except sqlite3.IntegrityError:
        print("❌ CPF já cadastrado no banco.")

    finally:
        conexao.close()


def listar_clientes():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT id, cpf, nome, fatura, limite, data_vencimento
        FROM clientes
    """)
    clientes = cursor.fetchall()
    conexao.close()

    print("\n📋 Lista de clientes:")
    if not clientes:
        print("Nenhum cliente cadastrado.")
        return

    for cliente in clientes:
        print("-" * 40)
        print(f"ID: {cliente[0]}")
        print(f"CPF: {cliente[1]}")
        print(f"Nome: {cliente[2]}")
        print(f"Fatura: R$ {cliente[3]:.2f}")
        print(f"Limite: R$ {cliente[4]:.2f}")
        print(f"Vencimento: {cliente[5]}")
    print("-" * 40)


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
# 2. CARREGAR RESPOSTAS
# ==========================================
def carregar_respostas():
    with open("respostas.json", "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


# ==========================================
# 3. IDENTIFICAR INTENÇÃO
# ==========================================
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
# 4. MENU
# ==========================================
def exibir_menu():
    print("\n" + "=" * 60)
    print("         CHATBOT OPERADORA DE CARTÃO DE CRÉDITO")
    print("=" * 60)
    print("Comandos disponíveis:")
    print(" - adicionar      -> cadastrar novo cliente")
    print(" - listar         -> listar clientes")
    print(" - entrar         -> login com CPF e senha")
    print(" - trocar cpf     -> trocar cliente atual")
    print(" - sair conta     -> remover cliente atual da sessão")
    print(" - sair           -> encerrar chatbot")
    print("\nOu faça perguntas como:")
    print(" - qual meu limite?")
    print(" - quero ver minha fatura")
    print(" - quando vence minha fatura?")
    print(" - esqueci minha senha")
    print(" - quero bloquear meu cartão")


def mostrar_cliente_logado(cliente_atual):
    if cliente_atual is None:
        print("\n👤 Nenhum cliente identificado no momento.")
    else:
        print(
            f"\n👤 Cliente atual: {cliente_atual['nome']} "
            f"(CPF: {cliente_atual['cpf']})"
        )


# ==========================================
# 5. LOGIN DO CLIENTE
# ==========================================
def entrar_cliente():
    cpf = input("Digite seu CPF (11 dígitos): ").strip()
    if not cpf_valido(cpf):
        print("❌ CPF inválido. Digite apenas 11 números.")
        return None

    senha = input("Digite sua senha: ").strip()
    if not senha:
        print("❌ A senha não pode ficar vazia.")
        return None

    cliente = buscar_cliente_por_cpf(cpf)

    if cliente:
        cpf_cliente, nome, senha_db, fatura, limite, data_vencimento = cliente

        if senha != senha_db:
            print("❌ Senha incorreta.")
            return None

        cliente_atual = {
            "cpf": cpf_cliente,
            "nome": nome,
            "fatura": fatura,
            "limite": limite,
            "data_vencimento": data_vencimento
        }
        print(f"✅ Cliente {nome} identificado com sucesso!")
        return cliente_atual

    print("❌ CPF não encontrado em nossa base de dados.")
    return None


# ==========================================
# 6. CHATBOT PRINCIPAL
# ==========================================
def iniciar_chatbot():
    criar_tabela()
    respostas = carregar_respostas()
    cliente_atual = None

    exibir_menu()
    mostrar_cliente_logado(cliente_atual)

    while True:
        pergunta = input("\nVocê: ").strip().lower()

        if pergunta == "sair":
            print("Chatbot: Atendimento encerrado.")
            break

        elif pergunta == "adicionar":
            adicionar_cliente()
            continue

        elif pergunta == "listar":
            listar_clientes()
            continue

        elif pergunta == "entrar":
            cliente_logado = entrar_cliente()
            if cliente_logado is not None:
                cliente_atual = cliente_logado
            mostrar_cliente_logado(cliente_atual)
            continue

        elif pergunta == "trocar cpf":
            cliente_logado = entrar_cliente()
            if cliente_logado is not None:
                cliente_atual = cliente_logado
            mostrar_cliente_logado(cliente_atual)
            continue

        elif pergunta == "sair conta":
            cliente_atual = None
            print("✅ Cliente removido da sessão atual.")
            mostrar_cliente_logado(cliente_atual)
            continue

        categoria_prevista = identificar_categoria(pergunta)

        if categoria_prevista is None:
            print("Chatbot: Desculpe, não entendi sua solicitação. Pode reformular a pergunta?")
            continue

        print(f"Categoria identificada: {categoria_prevista}")

        if categoria_prevista in ["fatura", "limite", "vencimento"]:
            if cliente_atual is None:
                print("Chatbot: Antes da consulta, use o comando 'entrar' para informar CPF e senha.")
                continue

            nome = cliente_atual["nome"]

            if categoria_prevista == "fatura":
                print(f"Chatbot: Olá, {nome}. Sua fatura atual é de R$ {cliente_atual['fatura']:.2f}")

            elif categoria_prevista == "limite":
                print(f"Chatbot: Olá, {nome}. Seu limite disponível cadastrado é de R$ {cliente_atual['limite']:.2f}")

            elif categoria_prevista == "vencimento":
                print(f"Chatbot: Olá, {nome}. A data de vencimento da sua fatura é {cliente_atual['data_vencimento']}")

        else:
            resposta = respostas.get(
                categoria_prevista,
                "Desculpe, não encontrei uma resposta para essa solicitação."
            )
            print(f"Chatbot: {resposta}")


if __name__ == "__main__":
    iniciar_chatbot()
import sqlite3

def conectar():
    return sqlite3.connect("dados.db")

def adicionar_cliente():
    print("\n📌 Cadastro de novo cliente")

    cpf = input("CPF: ").strip()
    nome = input("Nome: ").strip()

    # 🔐 NOVO CAMPO
    senha = input("Senha: ").strip()

    if not senha:
        print("❌ A senha não pode ser vazia.")
        return

    try:
        fatura = float(input("Valor da fatura: ").strip())
        limite = float(input("Limite: ").strip())
    except ValueError:
        print("❌ Fatura e limite precisam ser números.")
        return

    data_vencimento = input("Data de vencimento (YYYY-MM-DD): ").strip()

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

    conexao.close()

if __name__ == "__main__":
    adicionar_cliente()
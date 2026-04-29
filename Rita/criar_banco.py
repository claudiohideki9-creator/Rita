import sqlite3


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


def inserir_clientes_exemplo():
    clientes = [
        ("11111111111", "Claudio Yoshida", "1234", 350.75, 2000.00, "2026-04-20"),
        ("22222222222", "Maria Silva", "4321", 1200.50, 5000.00, "2026-04-15"),
        ("33333333333", "João Souza", "1111", 89.90, 1500.00, "2026-04-25"),
        ("44444444444", "Ana Costa", "2222", 560.00, 3000.00, "2026-04-18"),
        ("55555555555", "Carlos Lima", "3333", 999.99, 4500.00, "2026-04-10")
    ]

    conexao = conectar()
    cursor = conexao.cursor()

    for cliente in clientes:
        try:
            cursor.execute("""
                INSERT INTO clientes (cpf, nome, senha, fatura, limite, data_vencimento)
                VALUES (?, ?, ?, ?, ?, ?)
            """, cliente)
        except sqlite3.IntegrityError:
            pass

    conexao.commit()
    conexao.close()


if __name__ == "__main__":
    criar_tabela()
    inserir_clientes_exemplo()
    print("✅ Banco dados.db criado com sucesso!")
    print("✅ Clientes de exemplo inseridos!")
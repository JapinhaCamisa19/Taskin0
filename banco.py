# import sqlite3
# import os
#
# DB_FILE = os.path.join(os.path.dirname(__file__), "taskin.db")
#
# def get_connection():
#     # cria a conexão e configura para que as linhas sejam acessíveis por nome (dict-like)
#     conn = sqlite3.connect(DB_FILE, detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
#     conn.row_factory = sqlite3.Row
#     return conn
#
# def criar_banco():
#     conn = get_connection()
#     cur = conn.cursor()
#
#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS usuarios (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             nome TEXT NOT NULL,
#             usuario TEXT UNIQUE NOT NULL,
#             senha TEXT NOT NULL
#         )
#     """)
#
#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS clientes (
#             id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
#             nome_cliente TEXT,
#             telefone_cliente TEXT,
#             email_cliente TEXT,
#             cpf_cliente TEXT,
#             genero_cliente TEXT,
#             datanas_cliente TEXT
#         )
#     """)
#
#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS servicos (
#             id_servico INTEGER PRIMARY KEY AUTOINCREMENT,
#             nome_servico TEXT,
#             descricao_servico TEXT,
#             preco_servico REAL
#         )
#     """)
#
#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS ordens (
#             id_ordem INTEGER PRIMARY KEY AUTOINCREMENT,
#             id_cliente INTEGER,
#             id_servico INTEGER,
#             status_ordem TEXT,
#             data_abertura TEXT,
#             data_fechamento TEXT,
#             FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente),
#             FOREIGN KEY (id_servico) REFERENCES servicos(id_servico)
#         )
#     """)
#
#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS feedbacks (
#             id_feedback INTEGER PRIMARY KEY AUTOINCREMENT,
#             nome_adm_feedback TEXT,
#             avaliacao_adm TEXT
#         )
#     """)
#
#     # cria um usuário padrão se não existir
#     cur.execute("SELECT * FROM usuarios WHERE usuario = 'admin'")
#     if not cur.fetchone():
#         cur.execute("INSERT INTO usuarios (nome, usuario, senha) VALUES (?, ?, ?)",
#                     ("Administrador", "admin", "1234"))
#
#     conn.commit()
#     conn.close()
#
# if __name__ == "__main__":
#     criar_banco()
#     print("✅ Banco de dados 'taskin.db' criado com sucesso!")
import sqlite3

DB_NAME = "taskin.db"

def criar_banco():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # Clientes
    cur.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_cliente TEXT NOT NULL,
            telefone_cliente TEXT,
            email_cliente TEXT,
            cpf_cliente TEXT,
            genero_cliente TEXT,
            datanas_cliente TEXT
        )
    """)

    # Serviços
    cur.execute("""
        CREATE TABLE IF NOT EXISTS servicos (
            id_servico INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_servico TEXT NOT NULL,
            descricao_servico TEXT,
            preco_servico REAL
        )
    """)

    # Ordens
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ordens (
            id_ordem INTEGER PRIMARY KEY AUTOINCREMENT,
            id_cliente INTEGER,
            id_servico INTEGER,
            status_ordem TEXT,
            data_abertura TEXT,
            data_fechamento TEXT,
            FOREIGN KEY(id_cliente) REFERENCES clientes(id_cliente),
            FOREIGN KEY(id_servico) REFERENCES servicos(id_servico)
        )
    """)

    # Feedback
    cur.execute("""
        CREATE TABLE IF NOT EXISTS feedbacks (
            id_feedback INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_adm_feedback TEXT,
            avaliacao_adm TEXT
        )
    """)

    conn.commit()
    conn.close()

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


if __name__ == "__main__":
    criar_banco()
    print("✅ Banco de dados 'taskin.db' criado com sucesso!")

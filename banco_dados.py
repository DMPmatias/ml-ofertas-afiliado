import sqlite3
from pathlib import Path
from datetime import datetime

BANCO = Path(__file__).parent / "ofertas.db"


def inicializar_banco():
    with sqlite3.connect(BANCO) as conexao:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS anuncios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                produto TEXT NOT NULL,
                preco_original REAL,
                preco_atual REAL NOT NULL,
                desconto REAL,
                cupom TEXT,
                link TEXT NOT NULL,
                anuncio TEXT NOT NULL,
                data_criacao TEXT NOT NULL
            )
        """)

        colunas = {r[1] for r in conexao.execute("PRAGMA table_info(anuncios)")}
        for nome, tipo in {"imagem": "BLOB", "publicado": "INTEGER NOT NULL DEFAULT 0"}.items():
            if nome not in colunas:
                conexao.execute(f"ALTER TABLE anuncios ADD COLUMN {nome} {tipo}")
        conexao.execute("""CREATE TABLE IF NOT EXISTS publicacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT, anuncio_id INTEGER,
            produto TEXT NOT NULL, canal TEXT NOT NULL DEFAULT 'Telegram', data_publicacao TEXT NOT NULL
        )""")


def salvar_anuncio(produto, original, atual,
                   desconto, cupom, link, anuncio, imagem=None):

    with sqlite3.connect(BANCO) as conexao:
        cursor = conexao.execute("""
            INSERT INTO anuncios (
                produto, preco_original,
                preco_atual, desconto,
                cupom, link, anuncio,
                data_criacao, imagem
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            produto, original, atual,
            desconto, cupom, link, anuncio,
            datetime.now().isoformat(timespec="seconds"), imagem
        ))
        return cursor.lastrowid


def listar_anuncios():
    with sqlite3.connect(BANCO) as conexao:
        conexao.row_factory = sqlite3.Row

        registros = conexao.execute("""
            SELECT * FROM anuncios
            ORDER BY id DESC
        """).fetchall()

        return [dict(registro) for registro in registros]


def total_anuncios():
    with sqlite3.connect(BANCO) as conexao:
        return conexao.execute(
            "SELECT COUNT(*) FROM anuncios"
        ).fetchone()[0]


def excluir_anuncio(anuncio_id):
    with sqlite3.connect(BANCO) as conexao:
        conexao.execute(
            "DELETE FROM anuncios WHERE id = ?",
            (anuncio_id,)
        )

def registrar_publicacao(anuncio_id, produto):
    with sqlite3.connect(BANCO) as conexao:
        conexao.execute("UPDATE anuncios SET publicado=1 WHERE id=?", (anuncio_id,))
        conexao.execute("INSERT INTO publicacoes (anuncio_id, produto, canal, data_publicacao) VALUES (?, ?, 'Telegram', ?)", (anuncio_id, produto, datetime.now().isoformat(timespec="seconds")))


def listar_publicacoes():
    with sqlite3.connect(BANCO) as conexao:
        conexao.row_factory = sqlite3.Row
        return [dict(r) for r in conexao.execute("SELECT * FROM publicacoes ORDER BY id DESC")]

import sqlite3
from datetime import datetime, timedelta
from banco_dados import BANCO

def agora():
    return datetime.now().isoformat(timespec='seconds')

def iniciar():
    with sqlite3.connect(BANCO) as c:
        c.execute('''CREATE TABLE IF NOT EXISTS agenda (
            id INTEGER PRIMARY KEY, anuncio_id INTEGER NOT NULL,
            produto TEXT NOT NULL, horario TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pendente', detalhe TEXT DEFAULT '')''')

def listar():
    with sqlite3.connect(BANCO) as c:
        c.row_factory = sqlite3.Row
        return [dict(r) for r in c.execute('SELECT * FROM agenda ORDER BY horario DESC')]

def agendar(item, horario):
    if horario <= agora():
        raise ValueError('Escolha um horário futuro.')
    with sqlite3.connect(BANCO) as c:
        c.execute('INSERT INTO agenda (anuncio_id, produto, horario) VALUES (?,?,?)', (item['id'], item['produto'], horario))

def cancelar(id):
    with sqlite3.connect(BANCO) as c:
        c.execute("UPDATE agenda SET status='Cancelado' WHERE id=? AND status='Pendente'", (id,))

def reservar():
    with sqlite3.connect(BANCO) as c:
        c.row_factory = sqlite3.Row
        c.execute('BEGIN IMMEDIATE')
        c.execute("UPDATE agenda SET status='Falha', detalhe='Horário expirado; reagende após conferir o preço.' WHERE status='Pendente' AND horario < ?", ((datetime.now()-timedelta(minutes=15)).isoformat(timespec='seconds'),))
        r = c.execute("SELECT * FROM agenda WHERE status='Pendente' AND horario<=? ORDER BY horario,id LIMIT 1", (agora(),)).fetchone()
        if r:
            c.execute("UPDATE agenda SET status='Enviando' WHERE id=?", (r['id'],))
            return dict(r)

def finalizar(tarefa, sucesso, detalhe):
    with sqlite3.connect(BANCO) as c:
        c.execute('UPDATE agenda SET status=?, detalhe=? WHERE id=? AND status=\'Enviando\'', ('Publicado' if sucesso else 'Falha', detalhe, tarefa['id']))
        if sucesso:
            c.execute('UPDATE anuncios SET publicado=1 WHERE id=?', (tarefa['anuncio_id'],))
            c.execute("INSERT INTO publicacoes (anuncio_id, produto, canal, data_publicacao) VALUES (?,?,'Telegram',?)", (tarefa['anuncio_id'], tarefa['produto'], agora()))

import time
from banco_dados import inicializar_banco, listar_anuncios
from agenda import iniciar, reservar, finalizar
from telegram_bot import enviar_anuncio

def executar():
    inicializar_banco()
    iniciar()
    print('Agendador ativo. Verificando a fila a cada 10 segundos.', flush=True)
    while True:
        tarefa = reservar()
        if tarefa:
            item = next((r for r in listar_anuncios() if r['id']==tarefa['anuncio_id']), None)
            if item is None:
                sucesso, detalhe = False, 'Oferta excluída.'
            else:
                try:
                    sucesso, detalhe = enviar_anuncio(item['anuncio'].replace('*','').replace('~',''), item.get('imagem'))
                except Exception:
                    sucesso, detalhe = False, 'Envio incerto. Confira o canal antes de reagendar.'
            finalizar(tarefa, sucesso, 'Envio confirmado' if sucesso else 'Envio não confirmado. Confira o canal antes de reagendar.')
            print(f"Agenda {tarefa['id']}: {'Publicado' if sucesso else 'Falha'}", flush=True)
        else:
            time.sleep(10)

if __name__ == '__main__':
    try:
        executar()
    except KeyboardInterrupt:
        print('Agendador encerrado.')

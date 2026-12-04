import os
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(
    Path(__file__).parent / ".env",
    override=True
)


def enviar_anuncio(mensagem, imagem=None):

    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        return False, "Configure o arquivo .env"

    base = f"https://api.telegram.org/bot{token}"

    try:

        if imagem is not None:

            if len(mensagem) > 1024:
                return False, "Legenda muito longa para uma foto."

            resposta = requests.post(
                f"{base}/sendPhoto",
                data={
                    "chat_id": chat_id,
                    "caption": mensagem
                },
                files={
                    "photo": (
                        "produto.jpg",
                        imagem
                    )
                },
                timeout=30
            )

        else:

            resposta = requests.post(
                f"{base}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": mensagem
                },
                timeout=20
            )

        resultado = resposta.json()

        if resultado.get("ok"):
            return True, "Publicado com sucesso!"

        return False, resultado.get(
            "description",
            "Erro desconhecido"
        )

    except (requests.RequestException, ValueError):
        return False, "Falha na comunicacao com o Telegram."


if __name__ == "__main__":
    print("Modulo Telegram carregado.")

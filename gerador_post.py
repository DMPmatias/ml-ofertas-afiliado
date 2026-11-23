import random
import pyperclip

from mercado_livre import formatar_preco, calcular_desconto


CHAMADAS = [
    "🔥 OFERTA DO DIA!",
    "🔥 PREÇO BAIXOU!",
    "🔥 ACHADINHO DO MERCADO LIVRE!",
    "🔥 OFERTA IMPERDÍVEL!",
    "🔥 OLHA ESSE PREÇO!",
    "🔥 ACHADO DO DIA!"
]


def gerar_post(produto, link_divulgacao=None):

    titulo = produto["titulo"]
    preco = produto["preco"]
    preco_anterior = produto["preco_anterior"]

    desconto = calcular_desconto(
        preco,
        preco_anterior
    )

    chamada = random.choice(CHAMADAS)

    if link_divulgacao is None:
        link_divulgacao = produto["link"]

    texto = f"""{chamada}

{titulo}

"""

    if preco_anterior and desconto > 0:

        texto += (
            f"💰 De {formatar_preco(preco_anterior)} "
            f"por {formatar_preco(preco)} 🔥\n\n"
        )

    else:

        texto += (
            f"💰 Por apenas {formatar_preco(preco)} 🔥\n\n"
        )

    texto += (
        "🛒 Mercado Livre\n\n"
        f"👉 {link_divulgacao}\n\n"
        "⚡ Aproveite enquanto durar a oferta!"
    )

    return texto


def copiar_post(texto):
    pyperclip.copy(texto)
    print("\n✅ Publicação copiada para a área de transferência!")
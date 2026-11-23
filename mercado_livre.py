
import requests
from config import API_URL, SITE_ID, QUANTIDADE_RESULTADOS


def pesquisar_produtos(termo):
    url = f"{API_URL}/sites/{SITE_ID}/search"

    params = {
        "q": termo,
        "limit": QUANTIDADE_RESULTADOS
    }

    resposta = requests.get(url, params=params, timeout=15)

    if resposta.status_code != 200:
        print("\nERRO NA API DO MERCADO LIVRE")
        print("Status:", resposta.status_code)
        print("Resposta:", resposta.text)
        return []

    dados = resposta.json()

    produtos = []

    for item in dados.get("results", []):
        produtos.append({
            "id": item.get("id"),
            "titulo": item.get("title"),
            "preco": item.get("price"),
            "preco_anterior": item.get("original_price"),
            "link": item.get("permalink"),
            "thumbnail": item.get("thumbnail"),
            "vendido_por": item.get("seller", {}).get("nickname")
        })

    return produtos


def calcular_desconto(preco, preco_anterior):
    if not preco_anterior or preco_anterior <= preco:
        return 0

    desconto = ((preco_anterior - preco) / preco_anterior) * 100

    return round(desconto)


def formatar_preco(valor):
    if valor is None:
        return "Preço não informado"

    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mostrar_produtos(produtos):
    if not produtos:
        print("\nNenhum produto encontrado.")
        return

    print("\n" + "=" * 70)
    print("RESULTADOS")
    print("=" * 70)

    for i, produto in enumerate(produtos, start=1):
        preco = produto["preco"]
        preco_anterior = produto["preco_anterior"]

        desconto = calcular_desconto(preco, preco_anterior)

        print(f"\n{i}. {produto['titulo']}")
        print(f"   Preço: {formatar_preco(preco)}")

        if preco_anterior:
            print(f"   De: {formatar_preco(preco_anterior)}")

        if desconto > 0:
            print(f"   🔥 Desconto: {desconto}%")

        print(f"   Link: {produto['link']}")

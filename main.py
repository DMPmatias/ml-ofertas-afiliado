from mercado_livre import (
    pesquisar_produtos,
    mostrar_produtos
)

from gerador_post import (
    gerar_post,
    copiar_post
)


def escolher_produto(produtos):

    while True:

        try:

            escolha = int(
                input("\nDigite o número do produto: ")
            )

            if 1 <= escolha <= len(produtos):
                return produtos[escolha - 1]

            print("Número inválido.")

        except ValueError:
            print("Digite apenas um número.")


def pesquisar():

    termo = input(
        "\n🔎 Digite o produto que deseja pesquisar: "
    )

    print("\nPesquisando no Mercado Livre...")

    try:

        produtos = pesquisar_produtos(termo)

        mostrar_produtos(produtos)

        if not produtos:
            return

        produto = escolher_produto(produtos)

        print("\n" + "=" * 70)
        print("PUBLICAÇÃO")
        print("=" * 70)

        post = gerar_post(produto)

        print("\n")
        print(post)

        copiar = input(
            "\nCopiar publicação? [S/N]: "
        ).strip().upper()

        if copiar == "S":
            copiar_post(post)

    except Exception as erro:

        print("\n❌ Erro ao pesquisar produtos.")
        print(f"Detalhes: {erro}")


def main():

    while True:

        print("\n")
        print("=" * 70)
        print("       🛒 ML OFERTAS AFILIADO")
        print("=" * 70)

        print("\n1 - Pesquisar produto")
        print("2 - Sair")

        opcao = input("\nEscolha uma opção: ")

        if opcao == "1":
            pesquisar()

        elif opcao == "2":
            print("\nAté mais!")
            break

        else:
            print("\nOpção inválida.")


if __name__ == "__main__":
    main()
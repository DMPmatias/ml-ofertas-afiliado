import streamlit as st
import pandas as pd
from telegram_bot import enviar_anuncio
from urllib.parse import urlparse
from datetime import date, timedelta, datetime
import agenda
from io import BytesIO
from PIL import Image

from banco_dados import (
    inicializar_banco,
    salvar_anuncio,
    listar_anuncios,
    total_anuncios,
    excluir_anuncio, registrar_publicacao, listar_publicacoes
)

st.set_page_config(
    page_title="ML Ofertas Afiliado",
    page_icon="🛒",
    layout="wide"
)

inicializar_banco()
agenda.iniciar()


def moeda(valor):
    return f"R$ {valor:,.2f}".replace(
        ",", "X"
    ).replace(".", ",").replace("X", ".")


def publicar_telegram(anuncio, chave, imagem=None, anuncio_id=None, produto=None):

    st.subheader("📲 Publicar no Telegram")

    confirmar = st.checkbox(
        "Confirmo a publicação deste anúncio",
        key=f"telegram_confirmar_{chave}"
    )

    if st.button(
        "Publicar no Telegram",
        key=f"telegram_enviar_{chave}",
        disabled=not confirmar,
        type="primary",
        use_container_width=True
    ):

        mensagem = anuncio.replace("*", "").replace("~", "")

        with st.spinner("Publicando no Telegram..."):
            sucesso, retorno = enviar_anuncio(mensagem, imagem)

        if sucesso:
            try:
                registrar_publicacao(anuncio_id, produto)
                st.success(retorno)
            except Exception:
                st.warning("Enviado, mas registro local falhou. Confira o canal antes de repetir.")
        else:
            st.error(retorno)


st.markdown("""<style>
[data-testid="stMetric"] {background:#202632;border:1px solid #394150;border-radius:14px;padding:18px;}
[data-testid="stMetricValue"] {color:#FFE600;}
[data-testid="stSidebar"] {background:#181E28;}
.block-container {padding-top:4rem;}
</style>""", unsafe_allow_html=True)
st.title("🛒 ML Ofertas Afiliado")
st.caption("Central de pesquisa e divulgação de ofertas")

st.sidebar.title("🛒 ML Ofertas")
st.sidebar.caption("AFFILIATE MANAGER · 0.6.0")

pagina = st.sidebar.radio(
    "Navegação",
    [
        "📊 Dashboard",
        "🔎 Pesquisar produtos",
        "➕ Criar oferta",
        "📦 Minhas ofertas",
        "📲 Publicações",
        "📅 Agenda",
        "⚙️ Configurações"
    ]
)

st.sidebar.divider()
st.sidebar.warning("API: aguardando aprovação")
st.sidebar.success("Banco de dados conectado")
st.sidebar.info("Telegram: configurado")

registros = listar_anuncios()
publicacoes = listar_publicacoes()

if pagina == "📊 Dashboard":

    st.header("Visão geral")

    hoje = date.today().isoformat()

    anuncios_hoje = sum(
        r["data_criacao"].startswith(hoje)
        for r in registros
    )

    descontos = [
        r["desconto"] or 0 for r in registros
    ]

    media = (
        sum(descontos) / len(descontos)
        if descontos else 0
    )

    col1, col2, col3, col4 = st.columns(4)
    col4.metric("Envios registrados", len(publicacoes))

    col1.metric(
        "Anúncios cadastrados",
        total_anuncios(),
        border=True
    )

    col2.metric(
        "Anúncios hoje",
        anuncios_hoje,
        border=True
    )

    col3.metric(
        "Desconto médio",
        f"{media:.1f}%",
        border=True
    )

    st.divider()
    st.subheader("Atividade de publicações")
    dias = [date.today() - timedelta(days=i) for i in range(6,-1,-1)]
    dados = pd.DataFrame({"Dia": [d.strftime("%d/%m") for d in dias], "Envios": [sum(p["data_publicacao"].startswith(d.isoformat()) for p in publicacoes) for d in dias]})
    st.bar_chart(dados.set_index("Dia"), color="#FFE600")
    st.subheader("Últimos anúncios")

    if not registros:
        st.info("Nenhum anúncio cadastrado.")

    for item in registros[:5]:

        with st.container(border=True):
            st.subheader(item["produto"])
            if item.get("imagem"):
                st.image(item["imagem"], width=160)
            st.caption("Publicado" if item.get("publicado") else "Sem envio registrado")
            st.write(moeda(item["preco_atual"]))
            st.caption(item["data_criacao"])


elif pagina == "🔎 Pesquisar produtos":

    st.header("🔎 Pesquisar produtos")

    pesquisa = st.text_input(
        "Nome do produto",
        placeholder="Ex: Monitor 144Hz"
    )

    if st.button("Pesquisar", type="primary"):
        if pesquisa.strip():
            st.info("Aguardando integração com a API.")
        else:
            st.warning("Informe um produto.")


elif pagina == "➕ Criar oferta":

    st.header("📢 Criar anúncio")

    esquerda, direita = st.columns(2)
    with esquerda:
        with st.form("form_anuncio"):

            produto = st.text_input("Nome do produto")

            col1, col2 = st.columns(2)

            with col1:
                original = st.number_input(
                    "Preço original (R$)",
                    min_value=0.0,
                    step=0.01
                )

            with col2:
                atual = st.number_input(
                    "Preço promocional (R$)",
                    min_value=0.0,
                    step=0.01
                )

            cupom = st.text_input("Cupom (opcional)")
            link = st.text_input("Link de afiliado")

            foto = st.file_uploader(
                "Foto do produto (opcional)",
                type=["jpg", "jpeg", "png"]
            )

            gerar = st.form_submit_button(
                "Gerar e salvar anúncio",
                type="primary"
            )

        if gerar:

            link = link.strip()
            url = urlparse(link)

            if not produto.strip() or atual <= 0:
                st.warning("Preencha os dados do produto.")

            elif url.scheme != "https" or not url.hostname:
                st.warning("Informe um link HTTPS válido.")

            elif original > 0 and original < atual:
                st.warning("Confira os preços informados.")

            else:

                desconto = 0

                anuncio = "🔥 OFERTA IMPERDÍVEL!\n\n"
                anuncio += f"📦 {produto}\n\n"

                if original > atual:

                    desconto = (
                        1 - atual / original
                    ) * 100

                    anuncio += f"De: ~{moeda(original)}~\n"
                    anuncio += f"🏷️ {desconto:.0f}% OFF\n"

                anuncio += f"💰 Por: *{moeda(atual)}*\n\n"

                if cupom:
                    anuncio += f"🎟️ Cupom: {cupom}\n\n"

                anuncio += f"🛒 Compre aqui:\n{link}"
                anuncio += "\n\nPublicidade — link de afiliado."

                imagem = None
                if foto:
                    try:
                        with Image.open(foto) as img:
                            img.thumbnail((1600, 1600))
                            buf = BytesIO()
                            img.convert("RGB").save(buf, format="JPEG", quality=88)
                            imagem = buf.getvalue()
                    except Exception:
                        st.error("Foto inválida.")
                        st.stop()
                anuncio_id = salvar_anuncio(
                    produto,
                    original,
                    atual,
                    desconto,
                    cupom,
                    link,
                    anuncio, imagem
                )

                st.session_state["anuncio_id"] = anuncio_id
                st.session_state["produto_atual"] = produto
                st.session_state["anuncio"] = anuncio

                st.session_state["foto_produto"] = (
                    imagem
                )
                st.session_state["telegram_confirmar_novo"] = False
                st.success("Anúncio gerado e salvo!")

    with direita:
        if "anuncio" in st.session_state:

            st.subheader("Anúncio pronto para divulgação")

            imagem = st.session_state.get("foto_produto")

            if imagem:
                st.image(
                    imagem,
                    caption="Foto do produto",
                    width=350
                )

            st.code(
                st.session_state["anuncio"],
                language=None
            )

            st.divider()

            publicar_telegram(
                st.session_state["anuncio"],
                "novo",
                st.session_state.get("foto_produto"),
                st.session_state.get("anuncio_id"),
                st.session_state.get("produto_atual")
            )


elif pagina == "📦 Minhas ofertas":

    st.header("📋 Histórico de anúncios")

    filtro = st.text_input(
        "Buscar anúncio",
        placeholder="Digite o nome do produto"
    )

    filtrados = [
        item for item in registros
        if filtro.lower() in item["produto"].lower()
    ]

    st.metric("Anúncios encontrados", len(filtrados))

    if filtrados:

        tabela = pd.DataFrame([{k:v for k,v in r.items() if k != "imagem"} for r in filtrados])

        st.download_button(
            "📥 Exportar histórico CSV",
            data=tabela.to_csv(
                index=False,
                sep=";",
                decimal=","
            ).encode("utf-8-sig"),
            file_name="historico_ofertas.csv",
            mime="text/csv"
        )

    else:
        st.info("Nenhum anúncio encontrado.")

    for item in filtrados:

        with st.container(border=True):

            st.subheader(item["produto"])
            if item.get("imagem"):
                st.image(item["imagem"], width=160)
            st.caption("Publicado" if item.get("publicado") else "Sem envio registrado")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Preço original",
                moeda(item["preco_original"] or 0)
            )

            col2.metric(
                "Preço promocional",
                moeda(item["preco_atual"])
            )

            col3.metric(
                "Desconto",
                f'{item["desconto"] or 0:.0f}%'
            )

            st.caption(
                f'Cadastrado em: {item["data_criacao"]}'
            )

            with st.expander("Visualizar e copiar anúncio"):

                st.code(
                    item["anuncio"],
                    language=None
                )

            with st.expander("Publicar no Telegram"):

                publicar_telegram(
                    item["anuncio"],
                    f'historico_{item["id"]}',
                    item.get("imagem"), item["id"], item["produto"]
                )

            with st.expander("Excluir anúncio"):

                confirmar = st.checkbox(
                    "Confirmar exclusão",
                    key=f'confirmar_{item["id"]}'
                )

                if st.button(
                    "Excluir",
                    key=f'excluir_{item["id"]}',
                    disabled=not confirmar
                ):

                    excluir_anuncio(item["id"])
                    st.rerun()


elif pagina == "📲 Publicações":
    st.title("Histórico de publicações")
    if publicacoes:
        st.dataframe(pd.DataFrame(publicacoes), hide_index=True)
    else:
        st.info("Nenhum envio registrado nesta versão.")

elif pagina == "📅 Agenda":
    st.title("Agenda")
    st.caption("Horário local do Mac. Mantenha o agendador ativo.")
    if registros:
        with st.form("agendar_oferta"):
            ids = {r["id"]: r for r in registros}
            escolhido = st.selectbox("Oferta", list(ids), format_func=lambda i: f"#{i} — {ids[i]['produto']}")
            futuro = datetime.now() + timedelta(minutes=2)
            dia = st.date_input("Data", value=futuro.date(), min_value=date.today())
            hora = st.time_input("Horário", value=futuro.time().replace(second=0, microsecond=0), step=60)
            confirmar = st.checkbox("Autorizo o envio automático e conferi os preços")
            if st.form_submit_button("Agendar publicação", type="primary"):
                if not confirmar:
                    st.warning("Confirme a autorização.")
                else:
                    try:
                        agenda.agendar(ids[escolhido], datetime.combine(dia, hora).isoformat(timespec="seconds"))
                        st.success("Oferta agendada!")
                    except ValueError as e:
                        st.warning(str(e))
    else:
        st.info("Cadastre uma oferta primeiro.")
    if st.button("Atualizar fila"):
        st.rerun()
    for tarefa in agenda.listar():
        with st.container(border=True):
            st.write(tarefa["produto"])
            st.caption(f"{tarefa['horario']} — {tarefa['status']}")
            if tarefa["detalhe"]:
                st.caption(tarefa["detalhe"])
            if tarefa["status"] == "Pendente" and st.button("Cancelar", key=f"agenda_{tarefa['id']}"):
                agenda.cancelar(tarefa["id"])
                st.rerun()
    st.caption("Envios interrompidos podem ficar como Enviando. Confira o canal antes de reagendar. Atrasos superiores a 15 minutos expiram.")

elif pagina == "⚙️ Configurações":

    st.header("⚙️ Configurações")

    st.success("Interface local funcionando.")
    st.success("Banco de dados SQLite conectado.")
    st.warning("Aguardando aprovação do Mercado Livre.")

    st.write("Servidor de autenticação:")
    st.write("https://ml-ofertas-afiliado.onrender.com")

    st.info("Telegram configurado para publicações.")
    st.write("Versão do sistema: 0.6.0")

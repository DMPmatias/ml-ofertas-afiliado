import os
from flask import Flask, request

app = Flask(__name__)


@app.route("/")
def home():
    return """
    <h1>ML Ofertas Afiliado</h1>
    <p>Ferramenta de pesquisa de ofertas para afiliados.</p>
    <p>Servidor em funcionamento.</p>
    """


@app.route("/callback")
def callback():
    return "Endpoint OAuth preparado. Integracao pendente.", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="127.0.0.1", port=port)

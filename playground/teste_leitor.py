from app.knowledge.article_reader import ErroLeituraWeb, ler_artigo

URLS = [
    "https://pt.wikipedia.org/wiki/Rede_de_computadores",
    "http://127.0.0.1:11434/api/tags",
    "file:///etc/hosts",
]

for url in URLS:
    print("\n==>", url)
    try:
        artigo = ler_artigo(url)
        print(artigo.titulo, "|", artigo.dominio, "|", len(artigo.texto), "caracteres")
    except ErroLeituraWeb as erro:
        print("[recusado]", erro)
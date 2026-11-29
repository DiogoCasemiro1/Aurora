import json

import httpx
import trafilatura

URL = "https://pt.wikipedia.org/wiki/Rede_de_computadores"
CABECALHOS = {"User-Agent": "AURORA-estudos/0.1 (projeto pessoal de estudo em Python)"}

resposta = httpx.get(URL, headers=CABECALHOS, timeout=20.0, follow_redirects=True)
resposta.raise_for_status()
html = resposta.text

print("Status:", resposta.status_code)
print("Tipo de conteúdo:", resposta.headers.get("content-type"))
print("Tamanho do HTML:", len(html), "caracteres")

resultado = trafilatura.extract(html, url=URL, output_format="json", with_metadata=True)
if resultado is None:
    raise SystemExit("A Trafilatura não encontrou texto principal nesta página.")

dados = json.loads(resultado)
texto = dados.get("text", "")

print("\nTítulo:", dados.get("title"))
print("Autor:", dados.get("author"))
print("Data:", dados.get("date"))
print("Site:", dados.get("hostname"))
print("Tamanho do texto extraído:", len(texto), "caracteres")
print("\n--- Início do texto ---")
print(texto[:500])
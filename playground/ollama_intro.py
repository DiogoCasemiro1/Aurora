import httpx

URL = "http://localhost:11434/api/chat"

payload = {
    "model": "qwen3:4b",
    "messages": [
    {"role": "user", "content": "Qual é o meu nome?"}
],
    "stream": False,
    "think": False,
}

resposta = httpx.post(URL, json=payload, timeout=120.0)
resposta.raise_for_status()
dados = resposta.json()

print(dados["message"]["content"])

tokens = dados.get("eval_count", 0)
segundos = dados.get("eval_duration", 0) / 1e9
if segundos:
    print(f"\n{tokens} tokens em {segundos:.1f}s ({tokens / segundos:.1f} tokens/s)")
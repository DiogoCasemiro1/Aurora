import json
import time
from datetime import datetime

import httpx

URL = "http://localhost:11434/api/chat"
MODELO = "qwen3:8b"
MAXIMO_DE_VOLTAS = 5


# --- As ferramentas de verdade: funções comuns do Python ---

def data_hora_atual() -> str:
    return datetime.now().astimezone().strftime("%d/%m/%Y %H:%M")


def somar_valores(valores: list[float]) -> float:
    return round(sum(valores), 2)


FUNCOES = {"data_hora_atual": data_hora_atual, "somar_valores": somar_valores}

# --- A descrição das ferramentas, que é o que o modelo enxerga ---

FERRAMENTAS = [
    {
        "type": "function",
        "function": {
            "name": "data_hora_atual",
            "description": "Devolve a data e a hora atuais do usuário.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "somar_valores",
            "description": "Soma uma lista de valores numéricos (por exemplo, despesas em reais).",
            "parameters": {
                "type": "object",
                "properties": {
                    "valores": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "Os valores a somar.",
                    }
                },
                "required": ["valores"],
            },
        },
    },
]


def conversar(pergunta: str) -> str:
    mensagens = [
        {
            "role": "system",
            "content": "Você é a Aurora. Responda em português. "
            "Use as ferramentas quando precisar da data e hora ou de cálculos.",
        },
        {"role": "user", "content": pergunta},
    ]

    for _ in range(MAXIMO_DE_VOLTAS):
        resposta = httpx.post(
            URL,
            json={"model": MODELO, "messages": mensagens, "tools": FERRAMENTAS,
                  "stream": False, "think": False},
            timeout=180.0,
        )
        resposta.raise_for_status()
        mensagem = resposta.json()["message"]
        mensagens.append(mensagem)

        pedidos = mensagem.get("tool_calls")
        if not pedidos:
            return mensagem["content"]

        for pedido in pedidos:
            nome = pedido["function"]["name"]
            argumentos = pedido["function"]["arguments"]
            if isinstance(argumentos, str):
                argumentos = json.loads(argumentos)
            print(f"   [pedido do modelo] {nome}({argumentos})")

            funcao = FUNCOES.get(nome)
            if funcao is None:
                resultado = f"Ferramenta desconhecida: {nome}"
            else:
                try:
                    resultado = funcao(**argumentos)
                except Exception as erro:
                    resultado = f"Erro ao executar: {erro}"
            print(f"   [resultado] {resultado}")

            mensagens.append(
                {"role": "tool", "tool_name": nome, "content": json.dumps(resultado, ensure_ascii=False)}
            )

    return "(limite de voltas atingido)"


PERGUNTAS = [
    "Que horas são agora?",
    "Gastei 45,90 no mercado, 120 na farmácia e 33,50 no transporte. Quanto gastei no total?",
    "Qual é a capital da França?",
]

for pergunta in PERGUNTAS:
    print(f"\nVocê: {pergunta}")
    inicio = time.perf_counter()
    texto = conversar(pergunta)
    print(f"Aurora: {texto}")
    print(f"   ({time.perf_counter() - inicio:.1f} s)")
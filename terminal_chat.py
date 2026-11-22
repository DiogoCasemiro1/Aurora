"""Ponto de entrada do AURORA (versão de terminal)."""

from app.ai.base import ErroProvedorIA
from app.ai.ollama_provider import OllamaProvider
from app.core.assistant import Assistente
from app.memory import database
from app.core.logging_config import configurar_logs

configurar_logs()

AJUDA = "Comandos: /novo (nova conversa) e /sair (encerrar)"


def mostrar_ultimas_mensagens(assistente: Assistente) -> None:
    mensagens = assistente.historico()
    if not mensagens:
        return
    print("\n--- Últimas mensagens desta conversa ---")
    for m in mensagens[-6:]:
        quem = "Você" if m.papel == "usuario" else "Aurora"
        print(f"{quem}: {m.texto}")
    print("---")


def main() -> None:
    database.init_db()
    assistente = Assistente(OllamaProvider())
    assistente.iniciar()

    print("=== AURORA (terminal) ===")
    print(AJUDA)
    mostrar_ultimas_mensagens(assistente)

    while True:
        try:
            entrada = input("\nVocê: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAté logo!")
            break

        if not entrada:
            continue
        if entrada == "/sair":
            print("Até logo!")
            break
        if entrada == "/novo":
            assistente.nova_conversa()
            print("Nova conversa iniciada.")
            continue

        print("Aurora está pensando...")
        try:
            resposta = assistente.enviar(entrada)
        except ErroProvedorIA as erro:
            print(f"[Erro] {erro}")
            continue
        print(f"Aurora: {resposta}")


if __name__ == "__main__":
    main()
# AURORA

Agente pessoal inteligente em Python, executado localmente no macOS.

## Status

Versão 0.1: chat com interface gráfica (PySide6), histórico em SQLite
e modelo de linguagem local via Ollama.

## Requisitos

- macOS (desenvolvido em Apple Silicon)
- Python 3.12
- Ollama com o modelo `qwen3:8b` (`ollama pull qwen3:8b`)

## Instalação

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-dev.txt

## Como executar

Deixe o Ollama rodando (`ollama serve` ou o aplicativo) e, na pasta do projeto:

    source .venv/bin/activate
    python main.py

Versão de terminal, para diagnóstico: `python terminal_chat.py`.

## Testes

    pytest -v

## Configuração (variáveis de ambiente)

| Variável | Padrão |
|---|---|
| AURORA_OLLAMA_URL | http://localhost:11434 |
| AURORA_OLLAMA_MODEL | qwen3:8b |
| AURORA_OLLAMA_TIMEOUT | 120 (segundos) |
| AURORA_OLLAMA_NUM_CTX | 4096 |
| AURORA_DB_PATH | data/aurora.db |

## Estrutura

- `app/core`: configuração e núcleo do assistente
- `app/ai`: provedores de modelos de linguagem
- `app/memory`: banco de dados e histórico
- `app/interface`: janela, menu lateral e threads
- `tests`: testes automatizados
- `data`: dados locais (não versionados)
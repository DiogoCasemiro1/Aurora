from app.ai.base import MensagemChat
from app.ai.ollama_provider import OllamaProvider

provedor = OllamaProvider()
conversa = [
    MensagemChat("sistema", "Você é a Aurora, uma assistente pessoal. Responda sempre em português, de forma breve."),
    MensagemChat("usuario", "Quem é você?"),
]
print(provedor.responder(conversa))
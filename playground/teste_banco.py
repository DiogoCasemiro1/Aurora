from app.memory import conversations, database

database.init_db()

conversa = conversations.criar_conversa("Teste de persistência")
conversations.adicionar_mensagem(conversa.id, "usuario", "Olá, Aurora!")
conversations.adicionar_mensagem(conversa.id, "assistente", "Olá! Como posso ajudar?")

for c in conversations.listar_conversas():
    print(f"Conversa {c.id}: {c.titulo}")
    for m in conversations.listar_mensagens(c.id):
        print(f"   [{m.papel}] {m.texto}")
from app.knowledge.source_manager import ler_e_registrar
from app.memory import database
from app.memory import knowledge_memory as km
from app.memory.models import OrigemConhecimento

database.init_db()

fonte, situacao = ler_e_registrar("https://pt.wikipedia.org/wiki/Rede_de_computadores")
print(f"Fonte {fonte.id} ({situacao}): {fonte.titulo}")

topico = km.criar_ou_obter_topico("Redes de computadores")

# 1) Item extraído da fonte, com evidência real
item = km.adicionar_item(
    topico_id=topico.id,
    conteudo="Uma rede conecta hosts que trocam dados entre si.",
    origem=OrigemConhecimento.FONTE,
    fonte_id=fonte.id,
    evidencia="uma rede é um grupo de computadores e periféricos que se comunicam",
)
print(f"Item {item.id} registrado: {item.origem} / {item.verificacao}")

# 2) Uma "citação" inventada deve ser recusada
try:
    km.adicionar_item(
        topico_id=topico.id,
        conteudo="Redes só funcionam com cabos azuis.",
        origem=OrigemConhecimento.FONTE,
        fonte_id=fonte.id,
        evidencia="redes só funcionam com cabos azuis",
    )
except ValueError as erro:
    print("Recusado:", erro)

# 3) Uma interpretação da IA, sem evidência
km.adicionar_item(
    topico_id=topico.id,
    conteudo="Resumo (feito pela IA): redes são a base da internet.",
    origem=OrigemConhecimento.IA,
    fonte_id=fonte.id,
)

print("\nItens do tópico:")
for i in km.listar_itens(topico.id):
    print(f"  [{i.origem} | {i.verificacao}] {i.conteudo}")
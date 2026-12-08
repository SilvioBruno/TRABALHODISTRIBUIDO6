
import json
import os
import matplotlib.pyplot as plt

PASTA = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(PASTA, "resultados.json"), "r", encoding="utf-8") as arquivo:
    resultados = json.load(arquivo)

resultados = [r for r in resultados if "erro_fatal" not in r]

graficos = os.path.join(PASTA, "graficos")
os.makedirs(graficos, exist_ok=True)

tecnologias = ["REST", "GraphQL", "SOAP", "gRPC"]
metricas = {
    "tempo_medio_ms": ("Latência média", "Tempo (ms)", "latencia_media.png"),
    "p95_ms": ("Percentil 95 (P95)", "Tempo (ms)", "p95.png"),
    "throughput_rps": ("Throughput", "Requisições por segundo", "throughput.png"),
}

concorrencias = sorted(set(r["concorrencia"] for r in resultados))

# Gráficos de desempenho
for metrica, (titulo, eixo, nome_arquivo) in metricas.items():
    plt.figure(figsize=(10, 6))

    for tecnologia in tecnologias:
        dados = [
            next(
                (r[metrica] for r in resultados
                 if r["tecnologia"] == tecnologia
                 and r["concorrencia"] == c),
                None
            )
            for c in concorrencias
        ]

        plt.plot(concorrencias, dados, marker="o", label=tecnologia)

    plt.title(titulo + " por nível de concorrência")
    plt.xlabel("Concorrência (usuários)")
    plt.ylabel(eixo)
    plt.xticks(concorrencias)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(graficos, nome_arquivo), dpi=300)
    plt.close()

# Gráfico de taxa de erros
plt.figure(figsize=(10, 6))

for tecnologia in tecnologias:
    taxas = []

    for c in concorrencias:
        registro = next(
            (r for r in resultados
             if r["tecnologia"] == tecnologia
             and r["concorrencia"] == c),
            None
        )

        if registro:
            planejadas = registro["requisicoes_planejadas"]
            erros = registro["erros"]
            taxas.append((erros / planejadas) * 100 if planejadas else 0)
        else:
            taxas.append(0)

    plt.plot(concorrencias, taxas, marker="o", label=tecnologia)

plt.title("Taxa de erros por nível de concorrência")
plt.xlabel("Concorrência (usuários)")
plt.ylabel("Erros (%)")
plt.xticks(concorrencias)
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(graficos, "taxa_erros.png"), dpi=300)
plt.close()

print("Gráficos gerados com sucesso!")
print("Pasta:", graficos)

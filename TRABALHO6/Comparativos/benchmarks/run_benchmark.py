
import os
import sys

# Adiciona a raiz do projeto ao caminho de importação
RAIZ_PROJETO = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
sys.path.insert(0, RAIZ_PROJETO)

import json
import time
import urllib.request
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed

import grpc
from grpc_service import streaming_pb2, streaming_pb2_grpc


# ==========================================
# CONFIGURAÇÃO DOS SERVIÇOS
# ==========================================

REST_URL = "http://host.docker.internal:8001/usuarios"
GRAPHQL_URL = "http://host.docker.internal:8002/graphql"
SOAP_URL = "http://host.docker.internal:8003/"

GRPC_CHANNEL = grpc.insecure_channel(
    "host.docker.internal:50051"
)

GRPC_CLIENT = streaming_pb2_grpc.StreamingServiceStub(
    GRPC_CHANNEL
)


# ==========================================
# REQUISIÇÕES HTTP
# ==========================================

def requisicao_http(url, body=None, headers=None):
    request = urllib.request.Request(
        url,
        data=body,
        headers=headers or {},
        method="POST" if body is not None else "GET"
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


# REST
def testar_rest():
    return requisicao_http(REST_URL)


# GraphQL
def testar_graphql():
    body = json.dumps({
        "query": "{ usuarios }"
    }).encode("utf-8")

    resposta = requisicao_http(
        GRAPHQL_URL,
        body,
        {"Content-Type": "application/json"}
    )

    dados = json.loads(resposta)

    if "errors" in dados:
        raise Exception(str(dados["errors"]))

    return resposta


# SOAP
def testar_soap():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <soap11env:Envelope
    xmlns:soap11env="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:tns="streaming.soap">
        <soap11env:Body>
            <tns:listar_usuarios/>
        </soap11env:Body>
    </soap11env:Envelope>
    """

    return requisicao_http(
        SOAP_URL,
        xml.encode("utf-8"),
        {"Content-Type": "text/xml; charset=utf-8"}
    )


# gRPC
def testar_grpc():
    resposta = GRPC_CLIENT.ListarUsuarios(
        streaming_pb2.Vazio(),
        timeout=30
    )

    return resposta.dados


TECNOLOGIAS = {
    "REST": testar_rest,
    "GraphQL": testar_graphql,
    "SOAP": testar_soap,
    "gRPC": testar_grpc
}


# ==========================================
# EXECUÇÃO DO BENCHMARK
# ==========================================

def executar_benchmark(nome, funcao, concorrencia, total=100):

    tempos = []
    erros = 0
    detalhes_erros = []

    def executar_requisicao():
        inicio = time.perf_counter()

        try:
            funcao()

            duracao = (
                time.perf_counter() - inicio
            ) * 1000

            return duracao, None

        except Exception as erro:
            duracao = (
                time.perf_counter() - inicio
            ) * 1000

            return duracao, str(erro)

    inicio_total = time.perf_counter()

    with ThreadPoolExecutor(max_workers=concorrencia) as executor:

        tarefas = [
            executor.submit(executar_requisicao)
            for _ in range(total)
        ]

        for tarefa in as_completed(tarefas):

            duracao, erro = tarefa.result()

            if erro:
                erros += 1

                if len(detalhes_erros) < 3:
                    detalhes_erros.append(erro)

            else:
                tempos.append(duracao)

    duracao_total = time.perf_counter() - inicio_total

    latencias = sorted(tempos)

    if latencias:
        media = statistics.mean(latencias)
        p95 = latencias[int(0.95 * (len(latencias) - 1))]
        minimo = min(latencias)
        maximo = max(latencias)
    else:
        media = 0
        p95 = 0
        minimo = 0
        maximo = 0

    requisicoes_validas = len(tempos)

    throughput = (
        requisicoes_validas / duracao_total
        if duracao_total > 0 else 0
    )

    return {
        "tecnologia": nome,
        "concorrencia": concorrencia,
        "requisicoes_planejadas": total,
        "requisicoes_validas": requisicoes_validas,
        "erros": erros,
        "tempo_medio_ms": round(media, 3),
        "p95_ms": round(p95, 3),
        "minimo_ms": round(minimo, 3),
        "maximo_ms": round(maximo, 3),
        "throughput_rps": round(throughput, 2),
        "duracao_total_s": round(duracao_total, 3),
        "detalhes_erros": detalhes_erros
    }


# ==========================================
# EXECUÇÃO DOS CENÁRIOS
# ==========================================

def main():

    resultados = []

    cenarios = [10, 25, 50, 100]
    total_requisicoes = 100

    print("\n======================================")
    print(" BENCHMARK - TECNOLOGIAS DE SERVIÇOS")
    print("======================================")

    for concorrencia in cenarios:

        print(
            f"\n=== CONCORRÊNCIA: {concorrencia} USUÁRIOS ==="
        )

        for nome, funcao in TECNOLOGIAS.items():

            print(f"\nTestando {nome}...")

            try:

                resultado = executar_benchmark(
                    nome,
                    funcao,
                    concorrencia,
                    total_requisicoes
                )

                resultados.append(resultado)

                print(
                    f"Média: {resultado['tempo_medio_ms']} ms | "
                    f"P95: {resultado['p95_ms']} ms | "
                    f"Throughput: {resultado['throughput_rps']} req/s | "
                    f"Erros: {resultado['erros']}"
                )

                if resultado["detalhes_erros"]:
                    print(
                        "Detalhes:",
                        resultado["detalhes_erros"]
                    )

            except Exception as erro:

                print(f"FALHA EM {nome}: {erro}")

                resultados.append({
                    "tecnologia": nome,
                    "concorrencia": concorrencia,
                    "erro_fatal": str(erro)
                })

    # Salvar resultados
    caminho_resultados = os.path.join(
        RAIZ_PROJETO,
        "benchmarks",
        "resultados.json"
    )

    with open(
        caminho_resultados,
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            resultados,
            arquivo,
            indent=4,
            ensure_ascii=False
        )

    print("\n======================================")
    print("BENCHMARK FINALIZADO")
    print("Resultados salvos em benchmarks/resultados.json")
    print("======================================")

    GRPC_CHANNEL.close()


if __name__ == "__main__":
    main()

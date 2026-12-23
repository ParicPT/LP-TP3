"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 2(c) - Resultados experimentais do Jogo do Galo 2.0

Experiências que comprovam o funcionamento da estratégia do computador:
  1. Verificação exaustiva: todas as partidas possíveis contra QUALQUER adversário
     (todas as respostas em todas as jogadas) -> o computador nunca perde.
  2. Computador contra computador, 1000 partidas -> todas empatadas.
  3. Computador contra um jogador aleatório, 1000 + 1000 partidas -> nunca perde.
  4. Situações de jogo escolhidas (ganhar, bloquear, criar e defender um garfo, aberturas).
  5. Efeito da memoização: chamadas e tempo com e sem memória.
Os resultados são escritos na consola e resumidos em resultados/ex2_resumo.csv.
"""

import csv
import os
import random
import time

from galo_tabuleiro import (VAZIO, casas_livres, criar_tabuleiro, posicao_para_coordenadas,
                            procurar_vencedor, tabuleiro_de_texto, trocar_jogador)
import galo_estrategia
from galo_estrategia import (avaliar, jogadas_otimas, melhor_jogada, texto_analise,
                             valor_final)

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")
SEMENTE = 2026                 # semente fixa: os resultados repetem-se em cada execução
resumo = []                    # linhas do ficheiro ex2_resumo.csv


def partida_terminou(tabuleiro):
    vencedor, _ = procurar_vencedor(tabuleiro)
    return vencedor is not None or len(casas_livres(tabuleiro)) == 0


# ---------------------------------------------------------------------------
# 1. Verificação exaustiva
# ---------------------------------------------------------------------------

def explorar(tabuleiro, jogador, computador, contagem):
    """Percorre TODAS as partidas possíveis a partir desta posição.

    Na vez do computador seguem-se todas as jogadas que a estratégia pode escolher
    (todas as finalistas do desempate); na vez do adversário, todas as casas livres.
    Em cada fim de partida conta o resultado do ponto de vista do computador.
    """
    if partida_terminou(tabuleiro):
        vencedor, _ = procurar_vencedor(tabuleiro)
        if vencedor == computador:
            contagem["vitorias"] += 1
        elif vencedor is None:
            contagem["empates"] += 1
        else:
            contagem["derrotas"] += 1
        return
    if jogador == computador:
        jogadas = jogadas_otimas(tabuleiro, jogador)
    else:
        jogadas = casas_livres(tabuleiro)
    for posicao in jogadas:
        linha, coluna = posicao_para_coordenadas(posicao)
        tabuleiro[linha][coluna] = jogador
        explorar(tabuleiro, trocar_jogador(jogador), computador, contagem)
        tabuleiro[linha][coluna] = VAZIO


def experiencia_exaustiva():
    print("1. Verificação exaustiva (o adversário experimenta todas as jogadas possíveis)")
    print(f"   {'Computador':<11} {'Começa':<7} {'Partidas':>8} {'Vitórias':>8} {'Empates':>8} "
          f"{'Derrotas':>8}")
    for computador in ("X", "O"):
        for primeiro in ("X", "O"):
            contagem = {"vitorias": 0, "empates": 0, "derrotas": 0}
            explorar(criar_tabuleiro(), primeiro, computador, contagem)
            total = contagem["vitorias"] + contagem["empates"] + contagem["derrotas"]
            print(f"   {computador:<11} {primeiro:<7} {total:>8} {contagem['vitorias']:>8} "
                  f"{contagem['empates']:>8} {contagem['derrotas']:>8}")
            resumo.append(["exaustiva", f"computador {computador}, começa {primeiro}", total,
                           contagem["vitorias"], contagem["empates"], contagem["derrotas"]])


# ---------------------------------------------------------------------------
# 2 e 3. Partidas simuladas
# ---------------------------------------------------------------------------

def jogada_aleatoria(tabuleiro, jogador, gerador):
    """Um jogador fraco: escolhe uma casa livre ao acaso."""
    return gerador.choice(casas_livres(tabuleiro))


def jogada_computador(tabuleiro, jogador, gerador):
    return melhor_jogada(tabuleiro, jogador, gerador)


def simular(jogada_x, jogada_o, primeiro, gerador):
    """Joga uma partida sem consola e devolve (resultado, sequência de posições)."""
    tabuleiro = criar_tabuleiro()
    jogador = primeiro
    sequencia = []
    while not partida_terminou(tabuleiro):
        if jogador == "X":
            posicao = jogada_x(tabuleiro, jogador, gerador)
        else:
            posicao = jogada_o(tabuleiro, jogador, gerador)
        linha, coluna = posicao_para_coordenadas(posicao)
        tabuleiro[linha][coluna] = jogador
        sequencia.append(posicao)
        jogador = trocar_jogador(jogador)
    vencedor, _ = procurar_vencedor(tabuleiro)
    if vencedor is None:
        return "Empate", tuple(sequencia)
    return vencedor, tuple(sequencia)


def serie_de_partidas(descricao, jogada_x, jogada_o, partidas, gerador):
    """Joga 'partidas' partidas (quem começa alterna) e mostra o resumo."""
    resultados = {"X": 0, "O": 0, "Empate": 0}
    diferentes = set()                                  # conjunto: conta partidas distintas
    for i in range(partidas):
        primeiro = "X" if i % 2 == 0 else "O"
        resultado, sequencia = simular(jogada_x, jogada_o, primeiro, gerador)
        resultados[resultado] += 1
        diferentes.add(sequencia)
    print(f"   {descricao:<38} {partidas:>8} {resultados['X']:>8} {resultados['O']:>8} "
          f"{resultados['Empate']:>8} {len(diferentes):>10}")
    resumo.append(["simulação", descricao, partidas, resultados["X"], resultados["Empate"],
                   resultados["O"]])
    return resultados


def experiencia_simulacoes(partidas=1000):
    gerador = random.Random(SEMENTE)
    print(f"\n2/3. Partidas simuladas ({partidas} de cada; quem começa alterna)")
    print(f"   {'Jogo':<38} {'Partidas':>8} {'Vence X':>8} {'Vence O':>8} {'Empates':>8} "
          f"{'Distintas':>10}")
    serie_de_partidas("Computador (X) vs Computador (O)", jogada_computador, jogada_computador,
                      partidas, gerador)
    serie_de_partidas("Computador (X) vs aleatório (O)", jogada_computador, jogada_aleatoria,
                      partidas, gerador)
    serie_de_partidas("Aleatório (X) vs Computador (O)", jogada_aleatoria, jogada_computador,
                      partidas, gerador)
    serie_de_partidas("Aleatório (X) vs aleatório (O)", jogada_aleatoria, jogada_aleatoria,
                      partidas, gerador)


# ---------------------------------------------------------------------------
# 4. Situações de jogo escolhidas
# ---------------------------------------------------------------------------

SITUACOES = [
    # (descrição, posição em ordem de leitura, quem joga, jogadas corretas esperadas)
    ("Abertura: tabuleiro vazio", ".........", "X", {1, 3, 7, 9}),
    ("Resposta a uma abertura no canto", "X........", "O", {5}),
    ("Resposta a uma abertura no centro", "....X....", "O", {1, 3, 7, 9}),
    ("Ganhar em vez de bloquear", "XX.OO....", "X", {3}),
    ("Bloquear a ameaça do adversário", "OO..X...X", "X", {3}),
    ("Criar um garfo (duas ameaças)", "XO..X...O", "X", {4, 7}),
    ("Defender um garfo: cantos opostos", "X...O...X", "O", {2, 4, 6, 8}),
]


def experiencia_situacoes():
    print("\n4. Situações de jogo (G = ganha, E = empata, P = perde, com jogo perfeito)")
    for descricao, posicao, jogador, esperadas in SITUACOES:
        tabuleiro = tabuleiro_de_texto(posicao)
        otimas = set(jogadas_otimas(tabuleiro, jogador))
        correto = otimas <= esperadas
        print(f"\n   {descricao} (joga o {jogador})")
        for linha in texto_analise(tabuleiro, jogador).split("\n"):
            print("      " + linha)
        print(f"   Jogadas que o computador pode escolher: {sorted(otimas)}"
              f"   esperado: {sorted(esperadas)}   -> {'OK' if correto else 'ERRO'}")
        resumo.append(["situação", descricao, "", "", "", "OK" if correto else "ERRO"])


# ---------------------------------------------------------------------------
# 5. Efeito da memoização
# ---------------------------------------------------------------------------

def avaliar_sem_memoria(tabuleiro, jogador, contador):
    """O mesmo minimax de galo_estrategia.avaliar, mas sem o dicionário de memória."""
    contador[0] += 1
    valor = valor_final(tabuleiro)
    if valor is not None:
        return valor
    valores = []
    for posicao in casas_livres(tabuleiro):
        linha, coluna = posicao_para_coordenadas(posicao)
        tabuleiro[linha][coluna] = jogador
        valores.append(avaliar_sem_memoria(tabuleiro, trocar_jogador(jogador), contador))
        tabuleiro[linha][coluna] = VAZIO
    if jogador == "X":
        return max(valores)
    return min(valores)


def experiencia_memoizacao():
    print("\n5. Memoização (valor do tabuleiro vazio, vez do X)")
    contador = [0]
    inicio = time.perf_counter()
    valor = avaliar_sem_memoria(criar_tabuleiro(), "X", contador)
    tempo_sem = time.perf_counter() - inicio
    print(f"   Sem memória: valor {valor}, {contador[0]} chamadas, {tempo_sem:.2f} s")

    galo_estrategia.memoria.clear()
    galo_estrategia.estatisticas["chamadas"] = 0
    galo_estrategia.estatisticas["calculadas"] = 0
    inicio = time.perf_counter()
    valor = avaliar(criar_tabuleiro(), "X")
    tempo_com = time.perf_counter() - inicio
    est = galo_estrategia.estatisticas
    print(f"   Com memória: valor {valor}, {est['chamadas']} chamadas, "
          f"{est['calculadas']} posições calculadas, {tempo_com:.3f} s "
          f"({tempo_sem / tempo_com:.0f}x mais rápido)")
    resumo.append(["memoização", "sem memória (chamadas; segundos)", contador[0],
                   f"{tempo_sem:.2f}", "", ""])
    resumo.append(["memoização", "com memória (chamadas; posições; segundos)", est["chamadas"],
                   est["calculadas"], f"{tempo_com:.3f}", ""])


def main():
    os.makedirs(PASTA, exist_ok=True)
    print("=== Jogo do Galo 2.0: resultados experimentais ===\n")
    experiencia_exaustiva()
    experiencia_simulacoes()
    experiencia_situacoes()
    experiencia_memoizacao()
    caminho = os.path.join(PASTA, "ex2_resumo.csv")
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.writer(f, delimiter=";")           # ';' e vírgula decimal (Excel português)
        escritor.writerow(["experiência", "descrição", "partidas/chamadas", "vitórias X/computador",
                           "empates", "derrotas/vitórias O"])
        for linha in resumo:
            escritor.writerow([str(c).replace(".", ",") for c in linha])
    print(f"\nResumo gravado em {os.path.relpath(caminho, os.path.dirname(PASTA))}")


if __name__ == "__main__":
    main()

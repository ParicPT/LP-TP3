"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 2 - Jogo do Galo (Tic-Tac-Toe) - Versão 2.0 (programa principal)

Novidades em relação ao TP2:
  (i)   modo Humano (O) contra Computador (X);
  (ii)  modo Computador contra Computador (o computador joga com o X e com o O);
  (iii) o computador joga com a estratégia ganhadora (minimax), no módulo galo_estrategia.
O modo Humano contra Humano do TP2 continua disponível.

Regras: num tabuleiro 3x3, os jogadores X e O jogam alternadamente. Ganha quem
conseguir três símbolos iguais numa linha, numa coluna ou numa diagonal. Se as 9
casas ficarem preenchidas sem vencedor, a partida termina empatada.
Quem começa alterna de partida para partida (na 1.ª começa o X, na 2.ª o O, ...),
para que nenhum dos lados tenha sempre a vantagem de começar.

Os jogadores podem fazer várias partidas seguidas: o programa mantém e
apresenta o score (vitórias, derrotas e empates de cada jogador).

Módulos: galo_tabuleiro (tabuleiro e regras), galo_estrategia (jogadas do
computador) e galo_grafico (desenho com matplotlib).
"""

import os
import random

from galo_tabuleiro import (VAZIO, criar_tabuleiro, mostrar_tabuleiro, posicao_para_coordenadas,
                            procurar_vencedor, trocar_jogador)
from galo_estrategia import avaliar, descrever_valor, melhor_jogada
from galo_grafico import desenhar_tabuleiro

MODO_GRAFICO = True     # True: no fim de cada partida desenha também o tabuleiro (matplotlib)
PASTA_IMAGENS = None    # None: mostra o desenho numa janela; um caminho: grava-o em PNG nessa pasta
GERADOR = random.Random()   # sorteio entre jogadas igualmente boas do computador

HUMANO = "Humano"
COMPUTADOR = "Computador"

# Modos de jogo: para cada modo, quem controla o X e quem controla o O
MODOS = {
    1: {"X": HUMANO, "O": HUMANO},
    2: {"X": COMPUTADOR, "O": HUMANO},
    3: {"X": COMPUTADOR, "O": COMPUTADOR},
}
NOMES_MODOS = {
    1: "Humano contra Humano",
    2: "Humano (O) contra Computador (X)",
    3: "Computador contra Computador",
}


# ---------------------------------------------------------------------------
# Leitura de dados com validação
# ---------------------------------------------------------------------------

def ler_inteiro_no_intervalo(mensagem, minimo, maximo):
    """Pede um número inteiro ao utilizador até este estar no intervalo [minimo, maximo]."""
    while True:
        texto = input(mensagem)
        try:
            valor = int(texto)
        except ValueError:
            print(f"  Erro: '{texto}' não é um número inteiro. Tente novamente.")
            continue
        if minimo <= valor <= maximo:
            return valor
        print(f"  Erro: o valor tem de estar entre {minimo} e {maximo}. Tente novamente.")


def ler_jogada(tabuleiro, jogador):
    """Pede ao jogador humano uma posição livre (1-9) e devolve as coordenadas (igual ao TP2).

    O pedido repete-se se o texto não for um número inteiro, se o número
    estiver fora de 1-9 ou se a casa escolhida já estiver ocupada.
    """
    while True:
        texto = input(f"Jogador {jogador}, escolha uma posição (1-9): ")
        try:
            posicao = int(texto)
        except ValueError:
            print("  Jogada inválida: escreva um número de 1 a 9.")
            continue
        if posicao < 1 or posicao > 9:
            print("  Jogada inválida: a posição tem de estar entre 1 e 9.")
            continue
        linha, coluna = posicao_para_coordenadas(posicao)
        if tabuleiro[linha][coluna] != VAZIO:
            print(f"  Jogada inválida: a posição {posicao} já está ocupada.")
            continue
        return linha, coluna


def perguntar_sim_nao(mensagem):
    """Faz uma pergunta de resposta sim/não e devolve True (sim) ou False (não)."""
    while True:
        resposta = input(mensagem).strip().lower()
        if resposta == "s" or resposta == "sim":
            return True
        if resposta == "n" or resposta == "nao" or resposta == "não":
            return False
        print("  Responda 's' (sim) ou 'n' (não).")


# ---------------------------------------------------------------------------
# Uma partida
# ---------------------------------------------------------------------------

def jogada_do_computador(tabuleiro, jogador):
    """Escolhe a jogada do computador, mostra-a com a avaliação e devolve (linha, coluna)."""
    posicao = melhor_jogada(tabuleiro, jogador, GERADOR)
    linha, coluna = posicao_para_coordenadas(posicao)
    tabuleiro[linha][coluna] = jogador
    previsao = descrever_valor(avaliar(tabuleiro, trocar_jogador(jogador)), jogador)
    tabuleiro[linha][coluna] = VAZIO
    print(f"Computador ({jogador}) joga na posição {posicao}. "
          f"Com jogo perfeito dos dois lados, o computador {previsao}.")
    return linha, coluna


def guardar_ou_mostrar(tabuleiro, combinacao, titulo, numero):
    """Modo gráfico: desenha o tabuleiro final numa janela ou grava-o em PNG."""
    if not MODO_GRAFICO:
        return
    ficheiro = None
    if PASTA_IMAGENS is not None:
        ficheiro = os.path.join(PASTA_IMAGENS, f"partida_{numero}.png")
    desenhar_tabuleiro(tabuleiro, combinacao, titulo, ficheiro)


def jogar_partida(numero, tipos, primeiro):
    """Joga uma partida completa e devolve o resultado: 'X', 'O' ou 'Empate'.

    tipos    : dicionário {"X": HUMANO ou COMPUTADOR, "O": ...}
    primeiro : o jogador que começa ("X" ou "O")
    O ciclo é o do TP2 (no máximo 9 jogadas; termina com 'return' se alguém ganhar).
    A única diferença é quem escolhe a jogada: o teclado ou a estratégia.
    """
    tabuleiro = criar_tabuleiro()
    jogador = primeiro
    for jogada in range(9):
        mostrar_tabuleiro(tabuleiro)
        if tipos[jogador] == HUMANO:
            linha, coluna = ler_jogada(tabuleiro, jogador)
        else:
            linha, coluna = jogada_do_computador(tabuleiro, jogador)
        tabuleiro[linha][coluna] = jogador
        vencedor, combinacao = procurar_vencedor(tabuleiro)
        if vencedor is not None:                    # só quem acabou de jogar pode ter ganho
            mostrar_tabuleiro(tabuleiro, mostrar_numeros=False)
            print(f"*** Vitória do jogador {vencedor} ({tipos[vencedor]})! ***")
            guardar_ou_mostrar(tabuleiro, combinacao,
                               f"Partida {numero}: vitória do {vencedor} ({tipos[vencedor]})",
                               numero)
            return vencedor
        jogador = trocar_jogador(jogador)

    # Chegou aqui: as 9 casas foram preenchidas e ninguém ganhou
    mostrar_tabuleiro(tabuleiro, mostrar_numeros=False)
    print("*** Empate! ***")
    guardar_ou_mostrar(tabuleiro, None, f"Partida {numero}: empate", numero)
    return "Empate"


def mostrar_score(vitorias_x, vitorias_o, empates, tipos):
    """Mostra o score acumulado de todas as partidas (como no TP2, com o tipo de cada jogador).

    Basta guardar 3 contadores: as derrotas do X são as vitórias do O
    (e vice-versa) e os empates são comuns aos dois jogadores.
    """
    partidas = vitorias_x + vitorias_o + empates
    nome_x = f"X ({tipos['X']})"
    nome_o = f"O ({tipos['O']})"
    largura = max(len(nome_x), len(nome_o))
    print(f"Score ao fim de {partidas} partida(s):")
    print(f"  {'Jogador':<{largura}} | {'Vitórias':^8} | {'Derrotas':^8} | {'Empates':^7}")
    print("  " + "-" * largura + "-+-" + "-" * 8 + "-+-" + "-" * 8 + "-+-" + "-" * 7)
    print(f"  {nome_x:<{largura}} | {vitorias_x:^8} | {vitorias_o:^8} | {empates:^7}")
    print(f"  {nome_o:<{largura}} | {vitorias_o:^8} | {vitorias_x:^8} | {empates:^7}")


def escolher_modo():
    """Mostra os modos de jogo e devolve o número do modo escolhido."""
    print("Modos de jogo:")
    for numero in MODOS:
        print(f"  {numero} - {NOMES_MODOS[numero]}")
    return ler_inteiro_no_intervalo("Escolha o modo (1-3): ", 1, 3)


def main():
    """Programa principal: escolhe o modo, joga partidas sucessivas e mantém o score."""
    print("=== Jogo do Galo (Tic-Tac-Toe) - Versão 2.0 ===")
    print("Escolha a casa pelo seu número (1-9). Quem começa alterna de partida para partida.")
    modo = escolher_modo()
    tipos = MODOS[modo]
    print(f"\nModo: {NOMES_MODOS[modo]}")

    vitorias_x = 0
    vitorias_o = 0
    empates = 0
    numero = 0
    continuar = True
    while continuar:
        numero += 1
        if numero % 2 == 1:                 # partidas ímpares: começa o X; pares: começa o O
            primeiro = "X"
        else:
            primeiro = "O"
        print(f"\n=============== Partida {numero} (começa o {primeiro}) ===============")
        resultado = jogar_partida(numero, tipos, primeiro)
        if resultado == "X":
            vitorias_x += 1
        elif resultado == "O":
            vitorias_o += 1
        else:
            empates += 1
        print()
        mostrar_score(vitorias_x, vitorias_o, empates, tipos)
        continuar = perguntar_sim_nao("\nJogar outra partida? (s/n): ")

    print("\nFim do jogo. Obrigado por jogarem!")


if __name__ == "__main__":
    main()

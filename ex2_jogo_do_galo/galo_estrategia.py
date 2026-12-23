"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 2 - Jogo do Galo 2.0: estratégia ganhadora do computador

Algoritmo: minimax, isto é, a pesquisa completa da árvore de jogo a partir da
posição atual, supondo que os DOIS jogadores jogam sempre o melhor possível.

Valor de uma posição, sempre do ponto de vista do X (o X quer valores altos e o O
quer valores baixos):
    +(1 + casas vazias)   se o X já ganhou     (ganhar mais cedo vale mais)
    -(1 + casas vazias)   se o O já ganhou     (perder mais tarde custa menos)
     0                    se o tabuleiro está cheio sem vencedor (empate)
Se o jogo ainda não acabou:
    vez do X -> o MÁXIMO dos valores das posições a que o X pode chegar
    vez do O -> o MÍNIMO dos valores das posições a que o O pode chegar

A melhor jogada é a que leva à posição de melhor valor para quem joga. Como o valor
considera todas as respostas possíveis do adversário até ao fim do jogo, o
computador nunca perde: se uma jogada pudesse levar a uma derrota, o seu valor
seria pior do que o de uma jogada que empata.

Memoização: a mesma posição aparece por muitos caminhos (X em 1 e depois O em 5 é
igual a O em 5 e depois X em 1). O valor de cada posição é guardado num dicionário
na primeira vez que é calculado; nas vezes seguintes é só consultado. Assim, em vez
de 549 946 chamadas (a árvore completa a partir do tabuleiro vazio), há cerca de 5 500
posições diferentes para calcular. O valor de uma posição nunca muda, por isso a
memória pode ficar guardada entre partidas.

Desempate: muitas vezes há várias jogadas com o mesmo valor (no tabuleiro vazio
todas empatam com jogo perfeito). Entre elas o computador escolhe a que deixa ao
adversário MAIS respostas erradas (respostas que mudam o resultado a favor do
computador); se ainda houver empate, escolhe ao acaso. Por isso abre num canto
(o adversário só não perde se responder ao centro) e não numa casa lateral.
"""

import random

from galo_tabuleiro import (VAZIO, casas_livres, posicao_para_coordenadas,
                            procurar_vencedor, trocar_jogador)

memoria = {}                  # chave da posição -> valor minimax
estatisticas = {"chamadas": 0, "calculadas": 0}   # contadores para as experiências


def chave(tabuleiro, jogador):
    """Texto que identifica a posição: as 9 casas em ordem de leitura + quem joga.

    Exemplo: 'X   O    ' + 'X'. O jogador faz parte da chave porque o mesmo
    tabuleiro pode ter vez do X ou do O (depende de quem começou a partida).
    """
    texto = ""
    for linha in range(3):
        for coluna in range(3):
            texto += tabuleiro[linha][coluna]
    return texto + jogador


def valor_final(tabuleiro):
    """Se a partida acabou, devolve o seu valor (vitória, derrota ou empate); senão None."""
    vencedor, _ = procurar_vencedor(tabuleiro)
    vazias = len(casas_livres(tabuleiro))
    if vencedor == "X":
        return 1 + vazias
    if vencedor == "O":
        return -(1 + vazias)
    if vazias == 0:
        return 0
    return None


def avaliar(tabuleiro, jogador):
    """Valor minimax da posição quando é a vez de 'jogador' (recursivo, com memoização).

    As jogadas são experimentadas no próprio tabuleiro e desfeitas a seguir, para
    não copiar a lista a cada chamada. No fim da função o tabuleiro fica igual
    ao que era no início.
    """
    estatisticas["chamadas"] += 1
    k = chave(tabuleiro, jogador)
    if k in memoria:                               # já calculado antes: só consultar
        return memoria[k]
    estatisticas["calculadas"] += 1

    valor = valor_final(tabuleiro)
    if valor is None:                              # o jogo continua: ver todas as jogadas
        valores = []
        for posicao in casas_livres(tabuleiro):
            linha, coluna = posicao_para_coordenadas(posicao)
            tabuleiro[linha][coluna] = jogador                 # experimenta a jogada
            valores.append(avaliar(tabuleiro, trocar_jogador(jogador)))
            tabuleiro[linha][coluna] = VAZIO                   # desfaz a jogada
        if jogador == "X":
            valor = max(valores)
        else:
            valor = min(valores)
    memoria[k] = valor
    return valor


def valores_das_jogadas(tabuleiro, jogador):
    """Dicionário posição -> valor da posição a que se chega jogando lá (só casas livres)."""
    valores = {}
    for posicao in casas_livres(tabuleiro):
        linha, coluna = posicao_para_coordenadas(posicao)
        tabuleiro[linha][coluna] = jogador
        valores[posicao] = avaliar(tabuleiro, trocar_jogador(jogador))
        tabuleiro[linha][coluna] = VAZIO
    return valores


def melhor_valor(valores, jogador):
    """O melhor valor para 'jogador': o máximo para o X, o mínimo para o O."""
    if jogador == "X":
        return max(valores.values())
    return min(valores.values())


def respostas_erradas(tabuleiro, jogador, posicao):
    """Número de respostas do adversário que pioram o resultado dele, depois de 'jogador'
    jogar em 'posicao'.

    Exemplo: o X joga num canto do tabuleiro vazio; das 8 respostas do O, só o
    centro empata, as outras 7 perdem, por isso a função devolve 7.
    """
    linha, coluna = posicao_para_coordenadas(posicao)
    tabuleiro[linha][coluna] = jogador
    adversario = trocar_jogador(jogador)
    erradas = 0
    if valor_final(tabuleiro) is None:              # se a partida acabou, não há respostas
        valor_atual = avaliar(tabuleiro, adversario)
        for valor in valores_das_jogadas(tabuleiro, adversario).values():
            if (jogador == "X" and valor > valor_atual) or (jogador == "O" and valor < valor_atual):
                erradas += 1
    tabuleiro[linha][coluna] = VAZIO
    return erradas


def jogadas_otimas(tabuleiro, jogador):
    """Posições com o melhor valor e, entre essas, as que deixam mais respostas erradas.

    Todas as posições devolvidas são igualmente boas; o computador escolhe uma ao acaso.
    """
    valores = valores_das_jogadas(tabuleiro, jogador)
    melhor = melhor_valor(valores, jogador)
    candidatas = []
    for posicao in valores:
        if valores[posicao] == melhor:
            candidatas.append(posicao)
    erradas = {}
    for posicao in candidatas:
        erradas[posicao] = respostas_erradas(tabuleiro, jogador, posicao)
    mais = max(erradas.values())
    finalistas = []
    for posicao in candidatas:
        if erradas[posicao] == mais:
            finalistas.append(posicao)
    return finalistas


def melhor_jogada(tabuleiro, jogador, gerador=random):
    """Devolve a posição (1 a 9) em que o computador joga.

    'gerador' é o gerador de números aleatórios usado no desempate final; nas
    experiências passa-se um random.Random(semente) para os resultados serem
    reproduzíveis.
    """
    return gerador.choice(jogadas_otimas(tabuleiro, jogador))


def descrever_valor(valor, jogador):
    """Traduz um valor minimax para o ponto de vista de 'jogador': 'ganha', 'empata' ou 'perde'."""
    if valor == 0:
        return "empata"
    if (valor > 0 and jogador == "X") or (valor < 0 and jogador == "O"):
        return "ganha"
    return "perde"


def texto_analise(tabuleiro, jogador):
    """Quadro 3x3 com o resultado de cada jogada possível para 'jogador', com jogo perfeito
    dos dois lados: G = ganha, E = empata, P = perde (casas ocupadas mostram o símbolo).
    """
    valores = valores_das_jogadas(tabuleiro, jogador)
    letras = {"ganha": "G", "empata": "E", "perde": "P"}
    linhas = []
    for linha in range(3):
        casas = []
        for coluna in range(3):
            posicao = linha * 3 + coluna + 1
            if tabuleiro[linha][coluna] != VAZIO:
                casas.append(tabuleiro[linha][coluna])
            else:
                casas.append(letras[descrever_valor(valores[posicao], jogador)])
        linhas.append(" " + " | ".join(casas))
    return "\n---+---+---\n".join(linhas)

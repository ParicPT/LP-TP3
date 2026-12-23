"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 2 - Jogo do Galo 2.0: módulo do tabuleiro e das regras

Este módulo reúne o que no TP2 estava no início de ex2_jogo_do_galo.py: a
representação do tabuleiro, as regras (quem ganhou) e a apresentação em modo texto.
Passou a módulo próprio porque agora é usado por três programas: o jogo, a
estratégia do computador e as experiências.

Representação: o tabuleiro é um array bidimensional (lista de 3 listas);
tabuleiro[linha][coluna] vale "X", "O" ou " " (casa vazia). As casas são
escolhidas pelo número de 1 a 9, em ordem de leitura:

     1 | 2 | 3
    ---+---+---
     4 | 5 | 6
    ---+---+---
     7 | 8 | 9
"""

VAZIO = " "

# As 8 combinações vencedoras: cada uma é a lista das coordenadas (linha, coluna)
# das suas 3 casas (igual ao TP2).
COMBINACOES_VENCEDORAS = [
    [(0, 0), (0, 1), (0, 2)],   # linha de cima
    [(1, 0), (1, 1), (1, 2)],   # linha do meio
    [(2, 0), (2, 1), (2, 2)],   # linha de baixo
    [(0, 0), (1, 0), (2, 0)],   # coluna da esquerda
    [(0, 1), (1, 1), (2, 1)],   # coluna do meio
    [(0, 2), (1, 2), (2, 2)],   # coluna da direita
    [(0, 0), (1, 1), (2, 2)],   # diagonal principal
    [(0, 2), (1, 1), (2, 0)],   # diagonal secundária
]


def criar_tabuleiro():
    """Devolve um tabuleiro 3x3 vazio: uma lista com 3 linhas de 3 casas vazias.

    Cada linha é uma lista nova, criada dentro do ciclo. Escrever
    [[VAZIO] * 3] * 3 seria um erro: as 3 linhas seriam a MESMA lista e
    uma jogada apareceria ao mesmo tempo nas 3 linhas.
    """
    tabuleiro = []
    for i in range(3):
        tabuleiro.append([VAZIO, VAZIO, VAZIO])
    return tabuleiro


def posicao_para_coordenadas(posicao):
    """Converte uma posição de 1 a 9 (ordem de leitura) nas coordenadas (linha, coluna), de 0 a 2.

    Exemplo: posição 6 -> índice 5 -> linha 5 // 3 = 1, coluna 5 % 3 = 2.
    """
    indice = posicao - 1
    return indice // 3, indice % 3


def casas_livres(tabuleiro):
    """Devolve a lista das posições (1 a 9) ainda vazias, por ordem crescente. (Nova no TP3.)"""
    livres = []
    for posicao in range(1, 10):
        linha, coluna = posicao_para_coordenadas(posicao)
        if tabuleiro[linha][coluna] == VAZIO:
            livres.append(posicao)
    return livres


def procurar_vencedor(tabuleiro):
    """Percorre as 8 combinações vencedoras à procura de 3 símbolos iguais (igual ao TP2).

    Devolve o tuplo (simbolo, combinacao) da primeira combinação completa,
    por exemplo ("O", [(0, 2), (1, 1), (2, 0)]), ou (None, None) se ainda
    não houver vencedor.
    """
    for combinacao in COMBINACOES_VENCEDORAS:
        (l1, c1), (l2, c2), (l3, c3) = combinacao
        primeiro = tabuleiro[l1][c1]
        if (primeiro != VAZIO and primeiro == tabuleiro[l2][c2]
                and primeiro == tabuleiro[l3][c3]):
            return primeiro, combinacao
    return None, None


def trocar_jogador(jogador):
    """Devolve o outro jogador: 'X' -> 'O' e 'O' -> 'X' (igual ao TP2)."""
    if jogador == "X":
        return "O"
    return "X"


def tabuleiro_de_texto(texto):
    """Cria um tabuleiro a partir de 9 caracteres em ordem de leitura ('.' = casa vazia).

    Exemplo: tabuleiro_de_texto("X.O.X....") (nova no TP3; usada nos testes e nas
    experiências para escrever posições de jogo numa só linha).
    """
    tabuleiro = criar_tabuleiro()
    for i in range(9):
        if texto[i] in ("X", "O"):
            tabuleiro[i // 3][i % 3] = texto[i]
    return tabuleiro


def mostrar_tabuleiro(tabuleiro, mostrar_numeros=True):
    """Mostra o tabuleiro na consola (modo texto, igual ao TP2).

    Se mostrar_numeros for True, cada casa vazia mostra o número (1-9) que o
    jogador deve escrever para jogar nessa casa.
    """
    print()
    for linha in range(3):
        casas = []
        for coluna in range(3):
            simbolo = tabuleiro[linha][coluna]
            if simbolo == VAZIO and mostrar_numeros:
                simbolo = str(linha * 3 + coluna + 1)
            casas.append(simbolo)
        print(" " + " | ".join(casas))
        if linha < 2:                    # não há separador depois da última linha
            print("---+---+---")
    print()

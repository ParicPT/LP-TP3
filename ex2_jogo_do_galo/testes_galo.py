"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 2 - Testes automáticos do Jogo do Galo 2.0
"""

import builtins
import contextlib
import io
import random
import sys

import galo_estrategia
import galo_experiencias
import jogo_do_galo
from galo_tabuleiro import (COMBINACOES_VENCEDORAS, VAZIO, casas_livres, criar_tabuleiro,
                            posicao_para_coordenadas, procurar_vencedor, tabuleiro_de_texto,
                            trocar_jogador)
from galo_estrategia import (avaliar, chave, descrever_valor, jogadas_otimas, melhor_jogada,
                             valor_final, valores_das_jogadas)

total = 0
falhados = 0


def verificar(descricao, obtido, esperado):
    global total, falhados
    total += 1
    if obtido == esperado:
        print(f"  ok    {descricao}")
    else:
        falhados += 1
        print(f"  FALHA {descricao} (obtido {obtido!r}, esperado {esperado!r})")


def copia(tabuleiro):
    return [linha[:] for linha in tabuleiro]


def testes_tabuleiro():
    print("\n--- Tabuleiro e regras (vindos do TP2) ---")
    t = criar_tabuleiro()
    t[0][0] = "X"
    verificar("as linhas do tabuleiro são listas independentes", t[1][0], VAZIO)
    verificar("posição 6 -> (1, 2)", posicao_para_coordenadas(6), (1, 2))
    verificar("posição 1 -> (0, 0) e 9 -> (2, 2)",
              (posicao_para_coordenadas(1), posicao_para_coordenadas(9)), ((0, 0), (2, 2)))
    verificar("tabuleiro vazio: 9 casas livres", casas_livres(criar_tabuleiro()),
              [1, 2, 3, 4, 5, 6, 7, 8, 9])
    verificar("casas livres de 'X...O...X'", casas_livres(tabuleiro_de_texto("X...O...X")),
              [2, 3, 4, 6, 7, 8])
    verificar("tabuleiro vazio não tem vencedor", procurar_vencedor(criar_tabuleiro()),
              (None, None))
    for simbolo in ("X", "O"):
        for combinacao in COMBINACOES_VENCEDORAS:
            t = criar_tabuleiro()
            for linha, coluna in combinacao:
                t[linha][coluna] = simbolo
            verificar(f"{simbolo} ganha em {combinacao}", procurar_vencedor(t),
                      (simbolo, combinacao))
    verificar("trocar_jogador: X <-> O", (trocar_jogador("X"), trocar_jogador("O")), ("O", "X"))


def testes_estrategia():
    print("\n--- Estratégia (minimax) ---")
    vazio = criar_tabuleiro()
    verificar("tabuleiro vazio vale 0 (empate com jogo perfeito)", avaliar(vazio, "X"), 0)
    verificar("valor_final: X ganhou com 4 casas vazias -> +5",
              valor_final(tabuleiro_de_texto("XXXOO....")), 5)
    verificar("valor_final: O ganhou com 0 casas vazias -> -1",
              valor_final(tabuleiro_de_texto("XOXXOOOOX")), -1)
    verificar("valor_final: tabuleiro cheio sem vencedor -> 0",
              valor_final(tabuleiro_de_texto("XOXXOOOXX")), 0)
    verificar("valor_final: partida a decorrer -> None", valor_final(tabuleiro_de_texto("X........")),
              None)
    verificar("a chave inclui quem joga", (chave(vazio, "X") != chave(vazio, "O"),
                                           len(chave(vazio, "X"))), (True, 10))
    t = tabuleiro_de_texto("X...O....")
    antes = copia(t)
    avaliar(t, "X")
    valores_das_jogadas(t, "X")
    jogadas_otimas(t, "X")
    verificar("avaliar/jogadas_otimas não alteram o tabuleiro", t, antes)
    verificar("abertura: o computador escolhe um canto", set(jogadas_otimas(vazio, "X")),
              {1, 3, 7, 9})
    verificar("resposta a um canto: só o centro", jogadas_otimas(tabuleiro_de_texto("X........"),
                                                                "O"), [5])
    verificar("ganhar (3) em vez de bloquear (6)", jogadas_otimas(tabuleiro_de_texto("XX.OO...."),
                                                                  "X"), [3])
    verificar("bloquear a ameaça em 3", jogadas_otimas(tabuleiro_de_texto("OO..X...X"), "X"), [3])
    verificar("criar um garfo (4 ou 7)", set(jogadas_otimas(tabuleiro_de_texto("XO..X...O"), "X")),
              {4, 7})
    verificar("defender o garfo dos cantos opostos: uma lateral",
              set(jogadas_otimas(tabuleiro_de_texto("X...O...X"), "O")), {2, 4, 6, 8})
    gerador = random.Random(1)
    escolhas = {melhor_jogada(vazio, "X", gerador) for _ in range(40)}
    verificar("melhor_jogada escolhe sempre entre as jogadas ótimas", escolhas <= {1, 3, 7, 9}, True)
    verificar("descrever_valor: 0 -> empata; +3 para o X -> ganha; +3 para o O -> perde",
              (descrever_valor(0, "X"), descrever_valor(3, "X"), descrever_valor(3, "O")),
              ("empata", "ganha", "perde"))


def testes_experiencias():
    print("\n--- O computador nunca perde ---")
    for computador in ("X", "O"):
        for primeiro in ("X", "O"):
            contagem = {"vitorias": 0, "empates": 0, "derrotas": 0}
            galo_experiencias.explorar(criar_tabuleiro(), primeiro, computador, contagem)
            verificar(f"exaustivo: computador {computador}, começa {primeiro}: 0 derrotas",
                      contagem["derrotas"], 0)
    gerador = random.Random(5)
    resultados = []
    for i in range(50):
        resultado, _ = galo_experiencias.simular(galo_experiencias.jogada_computador,
                                                 galo_experiencias.jogada_computador,
                                                 "X" if i % 2 == 0 else "O", gerador)
        resultados.append(resultado)
    verificar("computador contra computador: 50 empates em 50", resultados.count("Empate"), 50)


def jogar_com_respostas(respostas, funcao):
    """Corre 'funcao' com input() a devolver as respostas dadas e sem escrever na consola."""
    fila = list(respostas)
    original = builtins.input
    builtins.input = lambda mensagem="": fila.pop(0)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return funcao()
    finally:
        builtins.input = original


def testes_programa():
    print("\n--- Programa principal (sem modo gráfico) ---")
    jogo_do_galo.MODO_GRAFICO = False
    jogo_do_galo.GERADOR = random.Random(3)
    tipos = jogo_do_galo.MODOS[3]
    resultado = jogar_com_respostas([], lambda: jogo_do_galo.jogar_partida(1, tipos, "X"))
    verificar("modo 3 (computador contra computador): empate", resultado, "Empate")
    # Modo 1 (do TP2): X ganha na linha de cima; inclui jogadas inválidas pelo meio
    tipos = jogo_do_galo.MODOS[1]
    resultado = jogar_com_respostas(["1", "4", "abc", "4", "2", "0", "5", "3"],
                                    lambda: jogo_do_galo.jogar_partida(1, tipos, "X"))
    verificar("modo 1 (humano contra humano): X ganha 1-2-3", resultado, "X")
    # Modo 2: o humano (O) começa e joga mal; o computador (X) tem de ganhar
    tipos = jogo_do_galo.MODOS[2]
    jogo_do_galo.GERADOR = random.Random(3)
    resultado = jogar_com_respostas(["2", "3", "9"],
                                    lambda: jogo_do_galo.jogar_partida(2, tipos, "O"))
    verificar("modo 2: o humano joga mal e o computador ganha", resultado, "X")


def correr_grupo(grupo):
    """Corre um grupo de testes; um erro inesperado conta como falha e os outros grupos continuam."""
    global total, falhados
    try:
        grupo()
    except Exception as erro:
        total += 1
        falhados += 1
        print(f"  FALHA {grupo.__name__}: erro inesperado {type(erro).__name__}: {erro}")


def main():
    print("=== Testes do Jogo do Galo 2.0 ===")
    for grupo in (testes_tabuleiro, testes_estrategia, testes_experiencias, testes_programa):
        correr_grupo(grupo)
    print(f"\nResultado: {total - falhados} de {total} testes passaram.")
    return falhados


if __name__ == "__main__":
    sys.exit(1 if main() else 0)

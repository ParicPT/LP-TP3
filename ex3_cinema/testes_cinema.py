"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 3 - Testes automáticos da gestão das salas de cinema
"""

import csv
import os
import sys
import tempfile

from cinema_config import SESSOES, ErroConfiguracao, ler_configuracao
from cinema_sala import (LIVRE, OCUPADO, bloco_livre, contar_ocupados, criar_sessao,
                         filas_com_lugares_consecutivos, letras_lugares, lotacao,
                         reservar_lugares, texto_fila)
from cinema_centro import (criar_centro, exportar_resumo_csv, ocupacao_sessao, receita_sessao,
                           reservar, resumo_centro, resumo_por_sessao, resumo_sala)

PASTA = os.path.dirname(os.path.abspath(__file__))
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


def verificar_erro_configuracao(descricao, conteudo):
    """Escreve 'conteudo' num ficheiro temporário e confirma que a leitura é recusada."""
    global total, falhados
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
        f.write(conteudo)
        caminho = f.name
    try:
        ler_configuracao(caminho)
        resultado = "aceite"
    except ErroConfiguracao:
        resultado = "recusado"
    finally:
        os.remove(caminho)
    verificar(descricao, resultado, "recusado")


def testes_configuracao():
    print("\n--- Ficheiro de configuração ---")
    salas = ler_configuracao(os.path.join(PASTA, "salas.csv"))
    verificar("5 salas no ficheiro", len(salas), 5)
    verificar("Sala 1 = sala do TP2: 15 filas, 10 lugares, 7,50 €",
              (salas[0]["filas"], salas[0]["lugares"], salas[0]["preco"]), (15, 10, 7.5))
    verificar("todas as salas têm tamanhos diferentes",
              len({(s["filas"], s["lugares"]) for s in salas}), 5)
    verificar("todas as salas têm preços diferentes", len({s["preco"] for s in salas}), 5)
    cab = "numero;nome;filas;lugares_por_fila;preco\n"
    verificar_erro_configuracao("cabeçalho errado é recusado", "sala;filas\n1;10\n")
    verificar_erro_configuracao("filas não numéricas são recusadas", cab + "1;A;dez;10;7,5\n")
    verificar_erro_configuracao("27 lugares por fila são recusados (só há 26 letras)",
                                cab + "1;A;10;27;7,5\n")
    verificar_erro_configuracao("salas fora de ordem são recusadas", cab + "2;A;10;10;7,5\n")
    verificar_erro_configuracao("preço 0 é recusado", cab + "1;A;10;10;0\n")
    verificar_erro_configuracao("ficheiro sem salas é recusado", cab)


def testes_sessao():
    print("\n--- Lugares de uma sessão (funções do TP2 generalizadas) ---")
    s = criar_sessao(6, 8)
    verificar("sessão 6 x 8: lotação 48", lotacao(s), 48)
    s[0][0] = OCUPADO
    verificar("as filas são listas independentes", s[1][0], LIVRE)
    verificar("letras de 20 lugares: A a T", letras_lugares(20), "ABCDEFGHIJKLMNOPQRST")
    s = criar_sessao(18, 20)
    verificar("bloco de 20 lugares numa fila de 20: livre", bloco_livre(s, 0, 0, 20), True)
    verificar("bloco a partir de T com 2 lugares: sai da fila", bloco_livre(s, 0, 19, 2), False)
    verificar("fila 19 numa sala de 18 filas: não existe", bloco_livre(s, 18, 0, 1), False)
    reservar_lugares(s, 9, 12, 8)                        # fila 10, lugares M a T
    verificar("reservar 8 lugares -> 8 ocupados", contar_ocupados(s), 8)
    verificar("fila 10, L a N já não está livre", bloco_livre(s, 9, 11, 3), False)
    verificar("fila 10, A a L continua livre", bloco_livre(s, 9, 0, 12), True)
    verificar("n = 13: a fila 10 já não serve", 10 in filas_com_lugares_consecutivos(s, 13), False)
    verificar("n = 12: a fila 10 ainda serve", 10 in filas_com_lugares_consecutivos(s, 12), True)
    verificar("texto da fila", texto_fila(criar_sessao(1, 3), 0), "Fila 01: . . .")


def testes_centro():
    print("\n--- Salas, sessões e totais ---")
    configuracao = ler_configuracao(os.path.join(PASTA, "salas.csv"))
    centro = criar_centro(configuracao)
    verificar("cada sala tem as 3 sessões, pela ordem das horas",
              [list(sala["sessoes"]) for sala in centro], [list(SESSOES)] * 5)
    verificar("criar_centro não altera a configuração lida", "sessoes" in configuracao[0], False)
    sala1 = centro[0]
    valor = reservar(sala1, "15h00", 4, 2, 4)            # fila 5, lugares C a F
    verificar("reservar 4 lugares na Sala 1 custa 4 x 7,50 = 30 €", valor, 30.0)
    verificar("a reserva das 15h00 não ocupa as 18h00 (matrizes diferentes)",
              ocupacao_sessao(sala1, "18h00")[0], 0)
    verificar("ocupação da sessão: (4, 150, 2.67 %)",
              (ocupacao_sessao(sala1, "15h00")[0], ocupacao_sessao(sala1, "15h00")[1],
               round(ocupacao_sessao(sala1, "15h00")[2], 2)), (4, 150, 2.67))
    try:
        reservar(sala1, "15h00", 4, 4, 3)                # E a G: E e F já estão ocupados
        recusou = False
    except ValueError:
        recusou = True
    verificar("reservar lugares ocupados lança ValueError", recusou, True)
    verificar("a reserva recusada não mudou nada", ocupacao_sessao(sala1, "15h00")[0], 4)
    sala5 = centro[4]                                    # VIP: 6 x 8, 12 €
    for fila in range(6):
        reservar(sala5, "21h00", fila, 0, 8)
    verificar("Sala 5 às 21h00 cheia: 100 %", ocupacao_sessao(sala5, "21h00")[2], 100.0)
    verificar("Sala 5 cheia: nenhuma fila com 1 lugar livre",
              filas_com_lugares_consecutivos(sala5["sessoes"]["21h00"], 1), [])
    verificar("receita da sessão cheia: 48 x 12 = 576 €", receita_sessao(sala5, "21h00"), 576.0)
    reservar(centro[2], "18h00", 0, 0, 20)               # Sala 3: uma fila de 20 a 9,50 €
    ocupados, lot, _, receita = resumo_centro(centro)
    verificar("total do centro: 4 + 48 + 20 = 72 lugares", ocupados, 72)
    verificar("lotação do centro em 3 sessões: 3 x 822 = 2466", lot, 2466)
    verificar("receita do centro: 30 + 576 + 190 = 796 €", receita, 796.0)
    soma_salas = sum(resumo_sala(s)[3] for s in centro)
    verificar("receita do centro = soma das receitas das salas", soma_salas, receita)
    por_hora = resumo_por_sessao(centro)
    verificar("receita por hora: 15h00 30 €, 18h00 190 €, 21h00 576 €",
              [por_hora[h][3] for h in SESSOES], [30.0, 190.0, 576.0])
    with tempfile.TemporaryDirectory() as pasta:
        caminho = os.path.join(pasta, "resumo.csv")
        exportar_resumo_csv(centro, caminho)
        with open(caminho, encoding="utf-8-sig") as f:
            linhas = list(csv.reader(f, delimiter=";"))
    verificar("CSV: cabeçalho + 15 sessões + 5 salas + total = 22 linhas", len(linhas), 22)
    verificar("CSV: última linha é o total do centro", (linhas[-1][0], linhas[-1][-1]),
              ("total", "796,00"))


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
    print("=== Testes da gestão das salas de cinema ===")
    for grupo in (testes_configuracao, testes_sessao, testes_centro):
        correr_grupo(grupo)
    print(f"\nResultado: {total - falhados} de {total} testes passaram.")
    return falhados


if __name__ == "__main__":
    sys.exit(1 if main() else 0)

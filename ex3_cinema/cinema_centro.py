"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 3 - O centro comercial: várias salas, cada uma com 3 sessões

Estrutura de dados:
    centro = lista de salas (a sala número n está na posição n - 1)
    sala   = dicionário {"numero": 1, "nome": "Sala 1", "filas": 15, "lugares": 10,
                         "preco": 7.5,
                         "sessoes": {"15h00": matriz, "18h00": matriz, "21h00": matriz}}
    matriz = ocupação de uma sessão (array bidimensional de 0/1, módulo cinema_sala)

O valor acumulado da venda de bilhetes NÃO é guardado numa variável: é calculado
sempre que é pedido, como lugares ocupados x preço do bilhete da sala. Não há
anulações nem preços diferentes dentro da mesma sala, por isso este valor é
exatamente a soma de todos os bilhetes vendidos até esse momento, e não existe
um segundo número que possa ficar diferente da ocupação real.
"""

import csv

from cinema_config import SESSOES
from cinema_sala import bloco_livre, contar_ocupados, criar_sessao, lotacao, reservar_lugares


def criar_centro(configuracao):
    """Cria o centro a partir da configuração (lista de salas): 3 sessões vazias por sala."""
    centro = []
    for dados in configuracao:
        sala = dict(dados)                     # cópia: não altera a configuração lida do ficheiro
        sala["sessoes"] = {}
        for hora in SESSOES:
            sala["sessoes"][hora] = criar_sessao(sala["filas"], sala["lugares"])
        centro.append(sala)
    return centro


def lotacao_sala(sala):
    """Lugares de UMA sessão da sala (filas x lugares por fila)."""
    return sala["filas"] * sala["lugares"]


def ocupacao_sessao(sala, hora):
    """Devolve (ocupados, lotação, taxa de ocupação em %) de uma sessão."""
    matriz = sala["sessoes"][hora]
    ocupados = contar_ocupados(matriz)
    total = lotacao(matriz)
    return ocupados, total, ocupados / total * 100


def receita_sessao(sala, hora):
    """Valor acumulado na venda de bilhetes de uma sessão: ocupados x preço."""
    return contar_ocupados(sala["sessoes"][hora]) * sala["preco"]


def resumo_sala(sala):
    """Totais da sala no dia (as 3 sessões): (ocupados, lotação, taxa %, receita)."""
    ocupados = 0
    total = 0
    receita = 0.0
    for hora in SESSOES:
        o, t, _ = ocupacao_sessao(sala, hora)
        ocupados += o
        total += t
        receita += receita_sessao(sala, hora)
    return ocupados, total, ocupados / total * 100, receita


def resumo_por_sessao(centro):
    """Totais de cada hora em todo o centro: {hora: (ocupados, lotação, taxa %, receita)}."""
    resumo = {}
    for hora in SESSOES:
        ocupados = 0
        total = 0
        receita = 0.0
        for sala in centro:
            o, t, _ = ocupacao_sessao(sala, hora)
            ocupados += o
            total += t
            receita += receita_sessao(sala, hora)
        resumo[hora] = (ocupados, total, ocupados / total * 100, receita)
    return resumo


def resumo_centro(centro):
    """Totais de todo o centro comercial: (ocupados, lotação, taxa %, receita)."""
    ocupados = 0
    total = 0
    receita = 0.0
    for sala in centro:
        o, t, _, r = resumo_sala(sala)
        ocupados += o
        total += t
        receita += r
    return ocupados, total, ocupados / total * 100, receita


def reservar(sala, hora, fila, inicio, n):
    """Reserva n lugares seguidos (índices a partir de 0) e devolve o valor a pagar.

    Lança ValueError se o bloco não existir ou tiver algum lugar ocupado; nesse
    caso a sessão não é alterada.
    """
    matriz = sala["sessoes"][hora]
    if not bloco_livre(matriz, fila, inicio, n):
        raise ValueError("os lugares pedidos não existem ou não estão todos livres")
    reservar_lugares(matriz, fila, inicio, n)
    return n * sala["preco"]


def texto_csv(valor):
    """Número com 2 casas e vírgula decimal, como o Excel português espera: 7.5 -> '7,50'."""
    return f"{valor:.2f}".replace(".", ",")


def linhas_resumo(centro):
    """Tabela (lista de listas) com uma linha por sala e sessão, pronta para escrever em CSV."""
    linhas = []
    for sala in centro:
        for hora in SESSOES:
            ocupados, total, taxa = ocupacao_sessao(sala, hora)
            linhas.append([sala["numero"], sala["nome"], hora, ocupados, total,
                           texto_csv(taxa), texto_csv(sala["preco"]),
                           texto_csv(receita_sessao(sala, hora))])
    return linhas


def exportar_resumo_csv(centro, caminho):
    """Grava o resumo por sala e sessão, os totais por sala e o total do centro num CSV
    (separador ';' e vírgula decimal, para abrir diretamente no Excel em português)."""
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.writer(f, delimiter=";")
        escritor.writerow(["sala", "nome", "sessao", "ocupados", "lotacao", "taxa_ocupacao_%",
                           "preco_bilhete", "receita"])
        escritor.writerows(linhas_resumo(centro))
        for sala in centro:
            ocupados, total, taxa, receita = resumo_sala(sala)
            escritor.writerow([sala["numero"], sala["nome"], "dia", ocupados, total,
                               texto_csv(taxa), texto_csv(sala["preco"]), texto_csv(receita)])
        ocupados, total, taxa, receita = resumo_centro(centro)
        escritor.writerow(["total", "Centro comercial", "dia", ocupados, total, texto_csv(taxa),
                           "", texto_csv(receita)])

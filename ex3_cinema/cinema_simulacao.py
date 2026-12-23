"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 3(b) - Resultados experimentais: simulação de um dia de vendas

Faz 1500 pedidos de reserva ao acaso (sala, sessão, número de lugares, fila e
lugar inicial), usando as MESMAS funções do programa principal. Os pedidos são
propositadamente ao acaso, por isso muitos são impossíveis (o bloco sai da fila
ou apanha lugares ocupados): também se testam as recusas. Confirma em cada
momento que:
  - a receita calculada pelo programa (ocupados x preço) é igual à soma do valor
    de todas as reservas aceites até esse momento (contabilidade feita à parte);
  - o número de lugares ocupados é igual à soma dos lugares reservados;
  - nenhum pedido recusado alterou a sala.
No fim mostra o resumo do dia, grava-o em CSV e desenha os gráficos em PNG.
A semente fixa faz com que os resultados sejam sempre os mesmos.
"""

import copy
import os
import random

import matplotlib
matplotlib.use("Agg")                  # só grava as imagens

from cinema_config import SESSOES, ler_configuracao
from cinema_centro import (criar_centro, exportar_resumo_csv, reservar, resumo_centro,
                           resumo_por_sessao, resumo_sala)
import cinema_graficos

PASTA = os.path.dirname(os.path.abspath(__file__))
PASTA_RESULTADOS = os.path.join(PASTA, "resultados")
SEMENTE = 2026
PEDIDOS = 1500
PROCURA_SESSOES = {"15h00": 1, "18h00": 2, "21h00": 3}   # a sessão das 21h00 é a mais procurada


def main():
    gerador = random.Random(SEMENTE)
    centro = criar_centro(ler_configuracao(os.path.join(PASTA, "salas.csv")))
    horas = []
    for hora in SESSOES:                                    # sorteio ponderado das sessões
        horas += [hora] * PROCURA_SESSOES[hora]

    aceites = 0
    recusados_fora = 0               # o bloco sairia da fila
    recusados_ocupados = 0           # algum lugar do bloco já estava ocupado
    receita_contabilizada = 0.0      # soma, feita à parte, do valor de cada reserva aceite
    lugares_contabilizados = 0
    verificacoes = 0
    for pedido in range(PEDIDOS):
        sala = gerador.choice(centro)
        hora = gerador.choice(horas)
        n = gerador.randint(1, 6)
        fila = gerador.randrange(sala["filas"])
        inicio = gerador.randrange(sala["lugares"])
        antes = copy.deepcopy(sala["sessoes"][hora])
        try:
            valor = reservar(sala, hora, fila, inicio, n)
            aceites += 1
            receita_contabilizada += valor
            lugares_contabilizados += n
        except ValueError:
            if inicio + n > sala["lugares"]:
                recusados_fora += 1
            else:
                recusados_ocupados += 1
            assert sala["sessoes"][hora] == antes, "um pedido recusado alterou a sessão"
        ocupados, _, _, receita = resumo_centro(centro)
        assert ocupados == lugares_contabilizados
        assert abs(receita - receita_contabilizada) < 1e-6
        verificacoes += 1

    print("=== Simulação de um dia de vendas ===")
    print(f"Pedidos: {PEDIDOS}  aceites: {aceites}  recusados: "
          f"{recusados_fora + recusados_ocupados} ({recusados_fora} com o bloco fora da fila, "
          f"{recusados_ocupados} com lugares já ocupados)")
    print(f"Verificações da receita e da ocupação, uma após cada pedido: {verificacoes}, "
          f"todas certas")
    print(f"Receita somada reserva a reserva: {receita_contabilizada:.2f} €\n")

    print(f"  {'Sala':<18}{'15h00':>9}{'18h00':>9}{'21h00':>9}{'Dia':>9}{'Receita':>12}")
    for sala in centro:
        taxas = []
        for hora in SESSOES:
            ocupados = sum(sum(fila) for fila in sala["sessoes"][hora])
            taxas.append(ocupados / (sala["filas"] * sala["lugares"]) * 100)
        _, _, taxa_dia, receita = resumo_sala(sala)
        print(f"  {sala['nome']:<18}" + "".join(f"{t:>7.1f} %" for t in taxas)
              + f"{taxa_dia:>7.1f} %{receita:>10.2f} €")
    por_hora = resumo_por_sessao(centro)
    ocupados, total, taxa, receita = resumo_centro(centro)
    print(f"  {'Centro comercial':<18}" + "".join(f"{por_hora[h][2]:>7.1f} %" for h in SESSOES)
          + f"{taxa:>7.1f} %{receita:>10.2f} €")
    print(f"  Lugares ocupados: {ocupados} de {total}")

    os.makedirs(PASTA_RESULTADOS, exist_ok=True)
    exportar_resumo_csv(centro, os.path.join(PASTA_RESULTADOS, "simulacao_resumo.csv"))
    cinema_graficos.desenhar_centro(centro, os.path.join(PASTA_RESULTADOS,
                                                         "simulacao_mapa_sessoes.png"))
    cinema_graficos.desenhar_resumo(centro, os.path.join(PASTA_RESULTADOS,
                                                         "simulacao_ocupacao_receita.png"))
    print(f"\nCSV e gráficos gravados em {os.path.relpath(PASTA_RESULTADOS, PASTA)}")


if __name__ == "__main__":
    main()

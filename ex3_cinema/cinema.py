"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 3 - Gestão de reserva de lugares em várias salas de cinema (Centro Comercial)
Programa principal.

Novidades em relação ao TP2 (uma sala com 15 x 10 lugares e uma só sessão):
  (i)   cada sala tem um número configurável de filas e de lugares por fila, e um
        preço de bilhete próprio (ficheiro salas.csv);
  (ii)  cada sala tem 3 sessões por dia, a horas fixas (15h00, 18h00 e 21h00);
  (iii) o programa gere ao mesmo tempo as 5 salas do centro comercial;
  (iv)  a qualquer momento pode ver-se a ocupação por sala/hora e o valor acumulado
        na venda de bilhetes, por sala e para todo o centro comercial.

Módulos: cinema_config (ficheiro de configuração), cinema_sala (lugares de uma
sessão), cinema_centro (salas, sessões e totais), cinema_graficos (matplotlib) e
entrada (leitura com validação).
"""

import os

from cinema_config import SESSOES, ErroConfiguracao, ler_configuracao
from cinema_sala import (bloco_livre, descrever_lugares, filas_com_lugares_consecutivos,
                         letras_lugares, mostrar_sessao_texto, texto_fila)
from cinema_centro import (criar_centro, exportar_resumo_csv, lotacao_sala, ocupacao_sessao,
                           receita_sessao, reservar, resumo_centro, resumo_por_sessao,
                           resumo_sala)
import cinema_graficos
from entrada import ler_inteiro_no_intervalo, ler_letra

PASTA = os.path.dirname(os.path.abspath(__file__))
FICHEIRO_SALAS = os.path.join(PASTA, "salas.csv")
PASTA_RESULTADOS = os.path.join(PASTA, "resultados")
MODO_GRAFICO = True     # True: as opções 1 e 4 também desenham (matplotlib)
PASTA_IMAGENS = None    # None: mostra os desenhos em janelas; um caminho: grava-os em PNG


# ---------------------------------------------------------------------------
# Escolhas e apresentação
# ---------------------------------------------------------------------------

def euros(valor):
    return f"{valor:.2f} €"


def juntar_numeros(numeros):
    """Devolve os números de uma lista separados por vírgulas, por exemplo '1, 4, 7'."""
    textos = []
    for numero in numeros:
        textos.append(str(numero))
    return ", ".join(textos)


def mostrar_salas(centro):
    """Lista as salas com as suas dimensões e o preço do bilhete."""
    print(f"  {'N.º':<4}{'Sala':<18}{'Filas':>6}{'Lugares/fila':>14}{'Lotação':>9}{'Bilhete':>10}")
    for sala in centro:
        print(f"  {sala['numero']:<4}{sala['nome']:<18}{sala['filas']:>6}{sala['lugares']:>14}"
              f"{lotacao_sala(sala):>9}{euros(sala['preco']):>10}")


def escolher_sala(centro):
    numero = ler_inteiro_no_intervalo(f"Sala (1 a {len(centro)}): ", 1, len(centro))
    return centro[numero - 1]


def escolher_sessao():
    texto = ", ".join(f"{i + 1} = {SESSOES[i]}" for i in range(len(SESSOES)))
    indice = ler_inteiro_no_intervalo(f"Sessão ({texto}): ", 1, len(SESSOES))
    return SESSOES[indice - 1]


def ficheiro_imagem(nome):
    """Caminho do PNG quando PASTA_IMAGENS está definida; None para mostrar numa janela."""
    if PASTA_IMAGENS is None:
        return None
    return os.path.join(PASTA_IMAGENS, nome)


# ---------------------------------------------------------------------------
# Opções do menu
# ---------------------------------------------------------------------------

def opcao_ver_sessao(centro):
    """Opção 1: mapa de ocupação de uma sessão, com a taxa de ocupação e a receita."""
    sala = escolher_sala(centro)
    hora = escolher_sessao()
    print(f"\n{sala['nome']} - sessão das {hora}")
    mostrar_sessao_texto(sala["sessoes"][hora])
    ocupados, total, taxa = ocupacao_sessao(sala, hora)
    print(f"Ocupados: {ocupados} | Livres: {total - ocupados} | Taxa de ocupação: {taxa:.2f} % | "
          f"Receita: {euros(receita_sessao(sala, hora))}")
    if MODO_GRAFICO:
        cinema_graficos.desenhar_sessao(sala, hora, ficheiro_imagem(
            f"sala{sala['numero']}_{hora}.png"))


def opcao_reservar(centro):
    """Opção 2: reserva de n lugares consecutivos numa fila de uma sessão (fluxo do TP2)."""
    sala = escolher_sala(centro)
    hora = escolher_sessao()
    matriz = sala["sessoes"][hora]
    letras = letras_lugares(sala["lugares"])
    n = ler_inteiro_no_intervalo(f"Quantos lugares consecutivos pretende reservar "
                                 f"(1 a {sala['lugares']})? ", 1, sala["lugares"])

    # Antes de pedir a fila, verifica se o pedido é possível em alguma fila desta sessão
    filas_possiveis = filas_com_lugares_consecutivos(matriz, n)
    if len(filas_possiveis) == 0:
        print(f"Lamentamos: na sessão das {hora} da {sala['nome']} não há nenhuma fila com "
              f"{n} lugares consecutivos livres.")
        return
    print(f"Filas com {n} lugares consecutivos livres: {juntar_numeros(filas_possiveis)}")

    fila = ler_inteiro_no_intervalo(f"Fila (1 a {sala['filas']}): ", 1, sala["filas"]) - 1
    inicio = ler_letra(f"Lugar inicial ({letras[0]} a {letras[-1]}): ", letras)

    if inicio + n > sala["lugares"]:
        print(f"Reserva impossível: a partir do lugar {letras[inicio]} só existem "
              f"{sala['lugares'] - inicio} lugar(es) até ao fim da fila.")
        return
    if not bloco_livre(matriz, fila, inicio, n):
        print("Reserva impossível: pelo menos um dos lugares pedidos já está ocupado.")
        print("  " + texto_fila(matriz, fila))
        return

    valor = reservar(sala, hora, fila, inicio, n)
    print(f"Reserva confirmada: {sala['nome']}, sessão das {hora}, "
          f"{descrever_lugares(matriz, fila, inicio, n)} "
          f"({n} x {euros(sala['preco'])} = {euros(valor)})")


def opcao_resumo(centro):
    """Opção 3: ocupação e valor acumulado por sala/hora, por sala e para todo o centro."""
    print("\nOcupação e valor acumulado na venda de bilhetes (até este momento)")
    print(f"  {'Sala':<18}{'Sessão':<8}{'Ocupados':>9}{'Lotação':>9}{'Taxa':>9}{'Receita':>12}")
    for sala in centro:
        for hora in SESSOES:
            ocupados, total, taxa = ocupacao_sessao(sala, hora)
            nome = sala["nome"] if hora == SESSOES[0] else ""
            print(f"  {nome:<18}{hora:<8}{ocupados:>9}{total:>9}{taxa:>7.1f} %"
                  f"{euros(receita_sessao(sala, hora)):>12}")
        ocupados, total, taxa, receita = resumo_sala(sala)
        print(f"  {'':<18}{'Total':<8}{ocupados:>9}{total:>9}{taxa:>7.1f} %{euros(receita):>12}")
    print("  " + "-" * 63)
    for hora, (ocupados, total, taxa, receita) in resumo_por_sessao(centro).items():
        print(f"  {'Todas as salas':<18}{hora:<8}{ocupados:>9}{total:>9}{taxa:>7.1f} %"
              f"{euros(receita):>12}")
    ocupados, total, taxa, receita = resumo_centro(centro)
    print(f"  {'CENTRO COMERCIAL':<18}{'Dia':<8}{ocupados:>9}{total:>9}{taxa:>7.1f} %"
          f"{euros(receita):>12}")


def opcao_graficos(centro):
    """Opção 4: mapa de todas as sessões e gráfico da ocupação e da receita."""
    if not MODO_GRAFICO:
        print("O modo gráfico está desligado (MODO_GRAFICO = False).")
        return
    cinema_graficos.desenhar_centro(centro, ficheiro_imagem("mapa_todas_as_sessoes.png"))
    cinema_graficos.desenhar_resumo(centro, ficheiro_imagem("ocupacao_e_receita.png"))
    if PASTA_IMAGENS is not None:
        print(f"Gráficos gravados em {os.path.relpath(PASTA_IMAGENS, PASTA)}")


def opcao_exportar(centro):
    """Opção 5: grava o resumo num ficheiro CSV (abre-se no Excel)."""
    os.makedirs(PASTA_RESULTADOS, exist_ok=True)
    caminho = os.path.join(PASTA_RESULTADOS, "resumo_centro_comercial.csv")
    exportar_resumo_csv(centro, caminho)
    print(f"Resumo gravado em {os.path.relpath(caminho, PASTA)}")


def mostrar_menu():
    print()
    print("------------------------- MENU -------------------------")
    print("1 - Ver a ocupação de uma sessão (sala e hora)")
    print("2 - Reservar lugares consecutivos numa sessão")
    print("3 - Ocupação e receita: por sala/hora, por sala e do centro")
    print("4 - Gráficos (mapa de todas as sessões, ocupação e receita)")
    print("5 - Exportar o resumo para CSV")
    print("0 - Terminar")


def main():
    """Programa principal: lê a configuração, cria as salas e repete o menu até à opção 0."""
    print("=== Gestão de reservas: salas de cinema do Centro Comercial ===")
    try:
        configuracao = ler_configuracao(FICHEIRO_SALAS)
    except (OSError, ErroConfiguracao) as erro:
        print(f"Não foi possível ler a configuração das salas "
              f"({os.path.relpath(FICHEIRO_SALAS, PASTA)}): {erro}")
        return
    centro = criar_centro(configuracao)
    print(f"{len(centro)} salas, sessões às {', '.join(SESSOES)}:")
    mostrar_salas(centro)

    opcao = -1
    while opcao != 0:
        mostrar_menu()
        opcao = ler_inteiro_no_intervalo("Opção: ", 0, 5)
        if opcao == 1:
            opcao_ver_sessao(centro)
        elif opcao == 2:
            opcao_reservar(centro)
        elif opcao == 3:
            opcao_resumo(centro)
        elif opcao == 4:
            opcao_graficos(centro)
        elif opcao == 5:
            opcao_exportar(centro)

    print("\n=== Fecho do dia ===")
    opcao_resumo(centro)


if __name__ == "__main__":
    main()

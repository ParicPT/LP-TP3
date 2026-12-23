"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 3 - Configuração das salas (leitura do ficheiro salas.csv)

Cada sala tem um número configurável de filas e de lugares por fila, e um preço
de bilhete próprio. Estes dados estão num ficheiro CSV, e não no código, para
que mudar uma sala (ou acrescentar uma sexta) não obrigue a alterar o programa.

Formato do ficheiro (separador ';', primeira linha = cabeçalho):
    numero;nome;filas;lugares_por_fila;preco
    1;Sala 1;15;10;7,50
O preço aceita vírgula ou ponto decimal.
"""

import csv

SESSOES = ("15h00", "18h00", "21h00")    # as 3 sessões diárias, a horas fixas (tuplo: não muda)
MAX_LUGARES_POR_FILA = 26                 # os lugares são identificados pelas letras A a Z
MAX_FILAS = 99                            # as filas aparecem com 2 algarismos (Fila 01 ...)
CAMPOS = ["numero", "nome", "filas", "lugares_por_fila", "preco"]


class ErroConfiguracao(Exception):
    """Erro no ficheiro de configuração das salas (indica a linha e o motivo)."""


def ler_numero(texto, linha, campo, inteiro):
    """Converte o texto de um campo num int ou num float; em caso de erro diz a linha e o campo."""
    try:
        if inteiro:
            return int(texto)
        return float(texto.replace(",", "."))
    except ValueError:
        raise ErroConfiguracao(f"linha {linha}: o campo '{campo}' tem de ser um número "
                               f"(encontrado: '{texto}')") from None


def ler_configuracao(caminho):
    """Lê o ficheiro das salas e devolve uma lista de dicionários, um por sala.

    Exemplo de elemento: {"numero": 1, "nome": "Sala 1", "filas": 15,
                          "lugares": 10, "preco": 7.5}
    Valida: cabeçalho, números positivos, limites de filas e de lugares,
    números de sala seguidos (1, 2, 3, ...) e pelo menos uma sala.
    """
    salas = []
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        leitor = csv.reader(f, delimiter=";")
        cabecalho = next(leitor, None)
        if cabecalho is None or [c.strip() for c in cabecalho] != CAMPOS:
            raise ErroConfiguracao(f"o cabeçalho tem de ser: {';'.join(CAMPOS)}")
        numero_linha = 1
        for campos in leitor:
            numero_linha += 1
            if len(campos) == 0 or campos[0].strip() == "":
                continue                                         # ignora linhas vazias
            if len(campos) != len(CAMPOS):
                raise ErroConfiguracao(f"linha {numero_linha}: esperados {len(CAMPOS)} campos, "
                                       f"encontrados {len(campos)}")
            sala = {
                "numero": ler_numero(campos[0].strip(), numero_linha, "numero", True),
                "nome": campos[1].strip(),
                "filas": ler_numero(campos[2].strip(), numero_linha, "filas", True),
                "lugares": ler_numero(campos[3].strip(), numero_linha, "lugares_por_fila", True),
                "preco": ler_numero(campos[4].strip(), numero_linha, "preco", False),
            }
            if sala["numero"] != len(salas) + 1:
                raise ErroConfiguracao(f"linha {numero_linha}: as salas têm de estar numeradas "
                                       f"1, 2, 3, ... (esperado {len(salas) + 1})")
            if not 1 <= sala["filas"] <= MAX_FILAS:
                raise ErroConfiguracao(f"linha {numero_linha}: filas entre 1 e {MAX_FILAS}")
            if not 1 <= sala["lugares"] <= MAX_LUGARES_POR_FILA:
                raise ErroConfiguracao(f"linha {numero_linha}: lugares por fila entre 1 e "
                                       f"{MAX_LUGARES_POR_FILA} (letras A a Z)")
            if sala["preco"] <= 0:
                raise ErroConfiguracao(f"linha {numero_linha}: o preço tem de ser positivo")
            salas.append(sala)
    if len(salas) == 0:
        raise ErroConfiguracao("o ficheiro não tem nenhuma sala")
    return salas

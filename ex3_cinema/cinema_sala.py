"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 3 - Operações sobre os lugares de UMA sessão de uma sala

São as funções do TP2 (criar_sala, bloco_livre, reservar_lugares, ...), agora
para salas de qualquer tamanho: em vez das constantes NUM_FILAS = 15 e
NUM_LUGARES = 10, as dimensões são lidas da própria matriz (len(sessao) e
len(sessao[0])). Assim o mesmo código serve para as 5 salas.

Representação (igual ao TP2): a ocupação de uma sessão é um array bidimensional,
sessao[fila][lugar], com LIVRE (0) ou OCUPADO (1). A fila 1 é sessao[0] e o lugar A
tem o índice 0.
"""

LIVRE = 0
OCUPADO = 1
ALFABETO = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def letras_lugares(num_lugares):
    """Etiquetas dos lugares de uma fila: 10 lugares -> 'ABCDEFGHIJ'."""
    return ALFABETO[:num_lugares]


def criar_sessao(num_filas, num_lugares):
    """Devolve a ocupação de uma sessão com todos os lugares livres.

    Cada fila é uma lista nova criada dentro do ciclo. Escrever
    [[LIVRE] * num_lugares] * num_filas seria um erro: as filas seriam a MESMA
    lista e reservar um lugar ocupá-lo-ia em todas as filas.
    """
    sessao = []
    for fila in range(num_filas):
        sessao.append([LIVRE] * num_lugares)
    return sessao


def num_filas(sessao):
    return len(sessao)


def num_lugares(sessao):
    return len(sessao[0])


def lotacao(sessao):
    """Número total de lugares da sessão (filas x lugares por fila)."""
    return num_filas(sessao) * num_lugares(sessao)


def contar_ocupados(sessao):
    """Percorre a matriz com dois ciclos encaixados e conta os lugares ocupados."""
    ocupados = 0
    for fila in range(num_filas(sessao)):
        for lugar in range(num_lugares(sessao)):
            if sessao[fila][lugar] == OCUPADO:
                ocupados += 1
    return ocupados


def bloco_livre(sessao, fila, inicio, n):
    """Indica (True/False) se os n lugares da fila, a começar no índice 'inicio', estão livres.

    Devolve False se o bloco sair da fila ou se algum dos n lugares estiver
    ocupado. Basta um lugar ocupado para responder False, por isso a função
    termina logo com 'return'. Os limites são verificados primeiro, para nunca
    se aceder a um índice que não existe (IndexError).
    """
    if fila < 0 or fila >= num_filas(sessao):
        return False
    if inicio < 0 or inicio + n > num_lugares(sessao):
        return False
    for lugar in range(inicio, inicio + n):
        if sessao[fila][lugar] == OCUPADO:
            return False
    return True


def reservar_lugares(sessao, fila, inicio, n):
    """Marca como ocupados os n lugares da fila a partir do índice 'inicio'.

    Deve ser chamada só depois de bloco_livre(...) ter devolvido True.
    A lista é alterada diretamente (não é preciso devolvê-la).
    """
    for lugar in range(inicio, inicio + n):
        sessao[fila][lugar] = OCUPADO


def filas_com_lugares_consecutivos(sessao, n):
    """Devolve os números das filas (1, 2, ...) que têm n lugares consecutivos livres.

    Para cada fila experimenta todos os inícios possíveis do bloco (de 0 até
    lugares - n); quando encontra um bloco livre, regista a fila e passa à
    seguinte (break), porque basta um bloco por fila.
    """
    filas = []
    for fila in range(num_filas(sessao)):
        for inicio in range(num_lugares(sessao) - n + 1):
            if bloco_livre(sessao, fila, inicio, n):
                filas.append(fila + 1)
                break
    return filas


def texto_fila(sessao, fila):
    """Texto de uma fila, por exemplo 'Fila 05: . . O O O . . . . .' (. livre, O ocupado)."""
    simbolos = []
    for lugar in range(num_lugares(sessao)):
        if sessao[fila][lugar] == OCUPADO:
            simbolos.append("O")
        else:
            simbolos.append(".")
    return f"Fila {fila + 1:02d}: " + " ".join(simbolos)


def mostrar_sessao_texto(sessao):
    """Mostra a ocupação na consola, com o ecrã e as letras dos lugares por cima."""
    letras = letras_lugares(num_lugares(sessao))
    largura = 2 * len(letras) - 1               # largura da zona dos lugares ("A B C ...")
    print(" " * 9 + f"{' ECRÃ ':-^{largura}}")
    print(" " * 9 + " ".join(letras))
    for fila in range(num_filas(sessao)):
        print(texto_fila(sessao, fila))
    print("(. = livre   O = ocupado)")


def descrever_lugares(sessao, fila, inicio, n):
    """Descrição de um bloco, por exemplo 'fila 5, lugares C a F'."""
    letras = letras_lugares(num_lugares(sessao))
    if n == 1:
        return f"fila {fila + 1}, lugar {letras[inicio]}"
    return f"fila {fila + 1}, lugares {letras[inicio]} a {letras[inicio + n - 1]}"

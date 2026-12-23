"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 3 - Módulo de leitura de dados com validação

No TP2 estas funções estavam repetidas dentro de cada programa. Agora estão num
só módulo, usado pelo programa principal do cinema (cinema.py).
"""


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


def ler_letra(mensagem, letras):
    """Pede uma letra de 'letras' (maiúscula ou minúscula) e devolve o seu índice (0, 1, ...).

    É preciso confirmar que o texto tem exatamente 1 carácter: em Python,
    "" in "ABCDEFGHIJ" e "AB" in "ABCDEFGHIJ" são ambos True (são pedaços
    do texto), mas não são letras de lugares válidas.
    """
    while True:
        texto = input(mensagem).strip().upper()
        if len(texto) == 1 and texto in letras:
            return letras.index(texto)
        print(f"  Erro: escreva uma única letra de {letras[0]} a {letras[-1]}.")


def perguntar_sim_nao(mensagem):
    """Faz uma pergunta de resposta sim/não e devolve True (sim) ou False (não)."""
    while True:
        resposta = input(mensagem).strip().lower()
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print("  Responda 's' (sim) ou 'n' (não).")

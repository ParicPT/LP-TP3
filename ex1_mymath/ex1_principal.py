"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 1(a) - Programa principal que usa a biblioteca MyMath

O utilizador escolhe a função no menu, indica o valor de entrada (e, nas séries
de Taylor, o número de termos N) e o programa mostra o resultado da MyMath.
Para referência, mostra também o valor da biblioteca math e a diferença entre
os dois. A opção 7 calcula todas as funções para valores de entrada predefinidos.

Os ângulos estão em radianos. Os valores podem ser escritos com ponto ou vírgula
decimal (1.5 ou 1,5) e como múltiplos de pi (pi, -pi, pi/4, 3pi/2, 2*pi).
"""

import math       # usada apenas para mostrar o valor de referência ao lado do da MyMath

import MyMath

N_MINIMO = 1
N_MAXIMO = 100


# ---------------------------------------------------------------------------
# Leitura de dados com validação
# ---------------------------------------------------------------------------

def interpretar_real(texto):
    """Converte o texto num float; aceita vírgula decimal e múltiplos de pi.

    Exemplos: "2,5" -> 2.5 ; "pi/4" -> 0.785... ; "-3pi/2" -> -4.712... ; "2*pi" -> 6.283...
    Lança ValueError se o texto não representar um número finito.
    """
    t = texto.strip().lower().replace(" ", "").replace(",", ".").replace("π", "pi")
    if "pi" not in t:
        valor = float(t)
    else:
        antes, depois = t.split("pi", 1)        # "3pi/2" -> "3" e "/2"
        antes = antes.rstrip("*")               # aceita também "3*pi/2"
        if antes in ("", "+"):
            coeficiente = 1.0
        elif antes == "-":
            coeficiente = -1.0
        else:
            coeficiente = float(antes)
        if depois == "":
            divisor = 1.0
        elif depois.startswith("/"):
            divisor = float(depois[1:])
        else:
            raise ValueError("depois de pi só pode vir /divisor")
        if divisor == 0:
            raise ValueError("divisão por zero")
        valor = coeficiente * MyMath.PI / divisor
    if valor != valor or valor in (float("inf"), float("-inf")):
        raise ValueError("o número tem de ser finito")
    return valor


def ler_real(mensagem):
    """Pede um número real até o texto ser válido; devolve (valor, texto escrito)."""
    while True:
        texto = input(mensagem)
        try:
            return interpretar_real(texto), texto.strip()
        except ValueError:
            print(f"  Erro: '{texto}' não é um número válido (exemplos: 2,5  -1  pi/4  3pi/2).")


def ler_inteiro_no_intervalo(mensagem, minimo, maximo, omissao=None):
    """Pede um inteiro em [minimo, maximo]; se omissao não for None, Enter aceita esse valor."""
    while True:
        texto = input(mensagem).strip()
        if texto == "" and omissao is not None:
            return omissao
        try:
            valor = int(texto)
        except ValueError:
            print(f"  Erro: '{texto}' não é um número inteiro. Tente novamente.")
            continue
        if minimo <= valor <= maximo:
            return valor
        print(f"  Erro: o valor tem de estar entre {minimo} e {maximo}. Tente novamente.")


# ---------------------------------------------------------------------------
# Apresentação dos resultados
# ---------------------------------------------------------------------------

def casas_decimais_corretas(valor, referencia):
    """Casas decimais em que valor está correto (maior d com |erro| <= 0,5 x 10^-d), em texto.

    Devolve "=" quando os dois valores são exatamente o mesmo float.
    """
    erro = abs(valor - referencia)
    if erro == 0:
        return "="
    return str(max(0, math.floor(-math.log10(2 * erro))))


def algarismos_corretos(valor, referencia):
    """Algarismos significativos corretos (maior s com |erro| / |ref| <= 0,5 x 10^-s).

    Devolve "=" quando os dois valores são exatamente o mesmo float (com erro 0 o
    logaritmo não está definido).
    """
    erro = abs(valor - referencia)
    if erro == 0:
        return "="
    if referencia == 0:
        return 0
    return max(0, math.floor(-math.log10(2 * erro / abs(referencia))))


def formatar(valor):
    """15 casas decimais para valores 'normais'; notação científica para muito pequenos ou grandes
    (com 15 casas decimais, 2.06e-9 apareceria como 0.000000002061154 e perderia algarismos)."""
    if valor == 0 or 1e-4 <= abs(valor) < 1e7:
        return f"{valor:.15f}"
    return f"{valor:.15e}"


def mostrar_comparacao(texto, n, valor, referencia):
    """Mostra o resultado da MyMath, o da math e a diferença entre os dois."""
    rotulo = "MyMath" if n is None else f"MyMath (N = {n})"
    largura = len(rotulo)
    print(f"  {rotulo} : {texto} = {formatar(valor)}")
    print(f"  {'math':<{largura}} : {texto} = {formatar(referencia)}")
    erro = abs(valor - referencia)
    if erro == 0:
        print("  Diferença: 0 (os dois valores são o mesmo float)")
        return
    casas = casas_decimais_corretas(valor, referencia)
    alg = algarismos_corretos(valor, referencia)
    print(f"  Diferença: {erro:.3e}  ({casas} casa{'s' if casas != '1' else ''} decima"
          f"{'is' if casas != '1' else 'l'} e {alg} algarismo{'s' if alg != 1 else ''} "
          f"significativo{'s' if alg != 1 else ''} corretos)")


def opcao_raiz():
    """Opção 1: raiz quadrada pelo algoritmo de Heron, com as iterações."""
    while True:
        a, texto = ler_real("Número a (a >= 0): ")
        if a >= 0:
            break
        print("  Erro: a raiz quadrada só está definida para a >= 0.")
    aproximacoes = MyMath.heron(a)
    print(f"  Iterações do algoritmo de Heron (x0 = (a + 1) / 2):")
    for k in range(len(aproximacoes)):
        print(f"    x{k:<3} = {formatar(aproximacoes[k])}")
    mostrar_comparacao(f"sqrt({texto})", None, aproximacoes[-1], math.sqrt(a))


def opcao_serie(nome, funcao_mymath, funcao_math):
    """Opções 2 a 6: uma função calculada pela série de Taylor com N termos."""
    x, texto = ler_real("x (radianos nas funções trigonométricas): ")
    n = ler_inteiro_no_intervalo(f"Número de termos N ({N_MINIMO} a {N_MAXIMO}, Enter = "
                                 f"{MyMath.N_TERMOS}): ", N_MINIMO, N_MAXIMO, MyMath.N_TERMOS)
    try:
        valor = funcao_mymath(x, n)
        referencia = funcao_math(x)
    except (ValueError, ZeroDivisionError, OverflowError) as erro:
        print(f"  Não é possível calcular {nome}({texto}): {erro}")
        return
    mostrar_comparacao(f"{nome}({texto})", n, valor, referencia)


def cot_math(x):
    """Cotangente com a biblioteca math (que não tem cot): 1 / tan(x)."""
    return 1 / math.tan(x)


# Funções e valores de entrada predefinidos da opção 7: (texto, função MyMath, função math, x)
VALORES_PREDEFINIDOS = [
    ("sqrt(2)", MyMath.sqrt, math.sqrt, 2.0),
    ("sqrt(10)", MyMath.sqrt, math.sqrt, 10.0),
    ("sin(pi/6)", MyMath.sin, math.sin, MyMath.PI / 6),
    ("sin(1)", MyMath.sin, math.sin, 1.0),
    ("cos(pi/3)", MyMath.cos, math.cos, MyMath.PI / 3),
    ("cos(2)", MyMath.cos, math.cos, 2.0),
    ("tan(pi/4)", MyMath.tan, math.tan, MyMath.PI / 4),
    ("tan(1)", MyMath.tan, math.tan, 1.0),
    ("cot(pi/4)", MyMath.cot, cot_math, MyMath.PI / 4),
    ("cot(0.5)", MyMath.cot, cot_math, 0.5),
    ("exp(1)", MyMath.exp, math.exp, 1.0),
    ("exp(-2)", MyMath.exp, math.exp, -2.0),
]


def opcao_tabela():
    """Opção 7: todas as funções para valores predefinidos (séries com N = N_TERMOS)."""
    print(f"\n  Séries de Taylor com N = {MyMath.N_TERMOS} termos")
    print(f"  {'Função':<10} {'MyMath':>20} {'math':>20} {'Diferença':>10}  Casas")
    for texto, funcao_mymath, funcao_math, x in VALORES_PREDEFINIDOS:
        valor = funcao_mymath(x)
        referencia = funcao_math(x)
        erro = abs(valor - referencia)
        print(f"  {texto:<10} {valor:>20.15f} {referencia:>20.15f} {erro:>10.1e}  "
              f"{casas_decimais_corretas(valor, referencia):>5}")
    print("  (Casas = casas decimais corretas; '=' = os dois valores são o mesmo float)")


def mostrar_menu():
    """Mostra as opções do programa."""
    print()
    print("------------------- MENU -------------------")
    print("1 - Raiz quadrada (algoritmo de Heron)")
    print("2 - Seno          sin(x)")
    print("3 - Cosseno       cos(x)")
    print("4 - Tangente      tan(x)")
    print("5 - Cotangente    cot(x)")
    print("6 - Exponencial   exp(x)")
    print("7 - Todas as funções para valores predefinidos")
    print("0 - Sair")


def main():
    """Programa principal: repete o menu até o utilizador escolher 0."""
    print("=== MyMath: biblioteca de funções matemáticas ===")
    print("Ângulos em radianos. Exemplos de valores: 2,5  -1  pi  pi/4  3pi/2")
    opcao = -1
    while opcao != 0:
        mostrar_menu()
        opcao = ler_inteiro_no_intervalo("Opção: ", 0, 7)
        if opcao == 1:
            opcao_raiz()
        elif opcao == 2:
            opcao_serie("sin", MyMath.sin, math.sin)
        elif opcao == 3:
            opcao_serie("cos", MyMath.cos, math.cos)
        elif opcao == 4:
            opcao_serie("tan", MyMath.tan, math.tan)
        elif opcao == 5:
            opcao_serie("cot", MyMath.cot, cot_math)
        elif opcao == 6:
            opcao_serie("exp", MyMath.exp, math.exp)
        elif opcao == 7:
            opcao_tabela()
    print("Fim do programa.")


if __name__ == "__main__":
    main()

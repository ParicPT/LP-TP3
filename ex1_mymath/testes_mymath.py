"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 1 - Testes automáticos da biblioteca MyMath

Cada teste compara o valor obtido com o esperado e escreve 'ok' ou 'FALHA'.
No fim mostra o resumo; o programa termina com código 1 se algum teste falhar.
"""

import math
import sys

import MyMath
from ex1_principal import interpretar_real

total = 0
falhados = 0


def registar(descricao, passou, detalhe=""):
    global total, falhados
    total += 1
    if passou:
        print(f"  ok    {descricao}")
    else:
        falhados += 1
        print(f"  FALHA {descricao} {detalhe}")


def verificar(descricao, obtido, esperado):
    registar(descricao, obtido == esperado, f"(obtido {obtido!r}, esperado {esperado!r})")


def verificar_proximo(descricao, obtido, esperado, tolerancia):
    """Os floats raramente são exatamente iguais: compara-se com uma tolerância."""
    registar(descricao, abs(obtido - esperado) <= tolerancia,
             f"(obtido {obtido!r}, esperado {esperado!r}, tolerância {tolerancia})")


def verificar_erro(descricao, funcao, tipo_erro):
    try:
        funcao()
    except tipo_erro:
        registar(descricao, True)
        return
    except Exception as erro:                       # outro tipo de erro também é falha
        registar(descricao, False, f"(lançou {type(erro).__name__})")
        return
    registar(descricao, False, f"(não lançou {tipo_erro.__name__})")


def testes_series_a_mao():
    print("\n--- Séries de Taylor: valores calculados à mão ---")
    verificar("taylor_sin(1, 1) = 1", MyMath.taylor_sin(1, 1), 1)
    verificar_proximo("taylor_sin(1, 2) = 1 - 1/6", MyMath.taylor_sin(1, 2), 1 - 1 / 6, 1e-16)
    verificar_proximo("taylor_sin(1, 3) = 1 - 1/6 + 1/120", MyMath.taylor_sin(1, 3),
                      1 - 1 / 6 + 1 / 120, 1e-16)
    verificar_proximo("taylor_cos(1, 3) = 1 - 1/2 + 1/24", MyMath.taylor_cos(1, 3),
                      1 - 1 / 2 + 1 / 24, 1e-16)
    verificar("taylor_cos(5, 1) = 1 (só o primeiro termo)", MyMath.taylor_cos(5, 1), 1.0)
    verificar_proximo("taylor_exp(1, 4) = 1 + 1 + 1/2 + 1/6", MyMath.taylor_exp(1, 4),
                      1 + 1 + 1 / 2 + 1 / 6, 1e-15)
    verificar_proximo("taylor_exp(2, 5) = 1 + 2 + 2 + 4/3 + 2/3 = 7", MyMath.taylor_exp(2, 5),
                      7.0, 1e-14)
    verificar_proximo("taylor_exp(-1, 3) = 1 - 1 + 1/2", MyMath.taylor_exp(-1, 3), 0.5, 1e-16)
    verificar_proximo("sin com |x| <= pi é a série pura: sin(2, 5) = taylor_sin(2, 5)",
                      MyMath.sin(2, 5), MyMath.taylor_sin(2, 5), 0)
    verificar_proximo("exp com |x| <= 1 é a série pura: exp(0.5, 4) = taylor_exp(0.5, 4)",
                      MyMath.exp(0.5, 4), MyMath.taylor_exp(0.5, 4), 0)


def testes_valores_conhecidos():
    print("\n--- Valores conhecidos e propriedades ---")
    pi = MyMath.PI
    verificar("sin(0) = 0", MyMath.sin(0.0), 0.0)
    verificar("cos(0) = 1", MyMath.cos(0.0), 1.0)
    verificar("exp(0) = 1", MyMath.exp(0.0), 1.0)
    verificar_proximo("sin(pi/6) = 0,5", MyMath.sin(pi / 6), 0.5, 1e-15)
    verificar_proximo("cos(pi/3) = 0,5", MyMath.cos(pi / 3), 0.5, 1e-15)
    verificar_proximo("sin(pi/2) = 1", MyMath.sin(pi / 2), 1.0, 1e-15)
    verificar_proximo("cos(pi) = -1", MyMath.cos(pi), -1.0, 1e-15)
    verificar_proximo("tan(pi/4) = 1", MyMath.tan(pi / 4), 1.0, 1e-15)
    verificar_proximo("cot(pi/4) = 1", MyMath.cot(pi / 4), 1.0, 1e-15)
    verificar_proximo("exp(1) = e", MyMath.exp(1.0), 2.718281828459045, 1e-15)
    for x in (0.3, 1.0, 2.5, -4.0, 10.0):
        verificar_proximo(f"sin^2 + cos^2 = 1 para x = {x}",
                          MyMath.sin(x) ** 2 + MyMath.cos(x) ** 2, 1.0, 1e-15)
        verificar_proximo(f"sin(-x) = -sin(x) para x = {x}", MyMath.sin(-x), -MyMath.sin(x), 1e-15)
        verificar_proximo(f"sin(x + 2pi) = sin(x) para x = {x}", MyMath.sin(x + 2 * pi),
                          MyMath.sin(x), 1e-14)
        verificar_proximo(f"tan(x) * cot(x) = 1 para x = {x}", MyMath.tan(x) * MyMath.cot(x),
                          1.0, 1e-14)
    verificar_proximo("exp(2 + 3) = exp(2) * exp(3) (erro relativo)",
                      MyMath.exp(5.0) / (MyMath.exp(2.0) * MyMath.exp(3.0)), 1.0, 1e-14)
    verificar_proximo("exp(-7) * exp(7) = 1", MyMath.exp(-7.0) * MyMath.exp(7.0), 1.0, 1e-14)
    verificar("exp(-800) = 0 (abaixo do menor float)", MyMath.exp(-800.0), 0.0)
    verificar("exp(1000) = infinito (acima do maior float)", MyMath.exp(1000.0), float("inf"))


def testes_heron():
    print("\n--- Raiz quadrada (Heron) ---")
    verificar("sqrt(0) = 0", MyMath.sqrt(0.0), 0.0)
    verificar("sqrt(1) = 1", MyMath.sqrt(1.0), 1.0)
    verificar_proximo("sqrt(4) = 2", MyMath.sqrt(4.0), 2.0, 1e-15)
    verificar_proximo("sqrt(2)^2 = 2", MyMath.sqrt(2.0) ** 2, 2.0, 1e-15)
    verificar_proximo("sqrt(1e-6) = 0,001", MyMath.sqrt(1e-6), 1e-3, 1e-18)
    verificar_proximo("sqrt(1e300) = 1e150 (erro relativo)", MyMath.sqrt(1e300) / 1e150, 1.0, 1e-15)
    verificar_proximo("sqrt(1e-20) = 1e-10 (erro relativo: a tolerância tem de ser relativa)",
                      MyMath.sqrt(1e-20) / 1e-10, 1.0, 1e-14)
    verificar("heron(1e20) para muito antes do limite de iterações (critério relativo)",
              len(MyMath.heron(1e20)) - 1 < 60, True)
    verificar("heron(2) começa em x0 = (2 + 1) / 2 = 1,5", MyMath.heron(2.0)[0], 1.5)
    verificar("heron(2) chega à raiz em 5 iterações", len(MyMath.heron(2.0)) - 1, 5)
    aprox = MyMath.heron(10.0)
    decrescente = all(aprox[k + 1] <= aprox[k] for k in range(len(aprox) - 1))
    verificar("as aproximações de heron(10) nunca sobem (x0 >= raiz)", decrescente, True)
    verificar("todas as aproximações de heron(10) são >= raiz(10)",
              all(x >= math.sqrt(10) - 1e-15 for x in aprox), True)
    verificar_proximo("sqrt(12345.6789) igual à math.sqrt (erro relativo)",
                      MyMath.sqrt(12345.6789) / math.sqrt(12345.6789), 1.0, 1e-15)


def testes_reducao():
    print("\n--- Redução do argumento ---")
    pi = MyMath.PI
    verificar("reduzir_angulo(1) = 1 (já está em [-pi, pi])", MyMath.reduzir_angulo(1.0), 1.0)
    for x in (4.0, -4.0, 10.0, 100.0, 1000.0):
        r = MyMath.reduzir_angulo(x)
        verificar(f"reduzir_angulo({x}) fica em [-pi, pi]", -pi <= r <= pi, True)
    verificar("reduzir_exponencial(10) = (0.625, 4): 10 = 0.625 x 2^4",
              MyMath.reduzir_exponencial(10.0), (0.625, 4))
    verificar("reduzir_exponencial(0.5) = (0.5, 0): sem redução",
              MyMath.reduzir_exponencial(0.5), (0.5, 0))
    pura = abs(MyMath.taylor_sin(100.0, 20) - math.sin(100.0))
    reduzida = abs(MyMath.sin(100.0, 20) - math.sin(100.0))
    verificar("sin(100): sem redução o erro é enorme (> 1)", pura > 1, True)
    verificar("sin(100): com redução o erro é < 1e-13", reduzida < 1e-13, True)


def testes_comparacao_math():
    print("\n--- Comparação com a biblioteca math (N = 20) ---")
    maior = {"sin": 0.0, "cos": 0.0, "exp": 0.0}
    for k in range(-100, 101):
        x = k / 10                                      # x de -10 a 10, de 0,1 em 0,1
        maior["sin"] = max(maior["sin"], abs(MyMath.sin(x) - math.sin(x)))
        maior["cos"] = max(maior["cos"], abs(MyMath.cos(x) - math.cos(x)))
        maior["exp"] = max(maior["exp"], abs(MyMath.exp(x) - math.exp(x)) / math.exp(x))
    verificar("sin: erro absoluto < 1e-14 em 201 pontos de [-10, 10]", maior["sin"] < 1e-14, True)
    verificar("cos: erro absoluto < 1e-14 em 201 pontos de [-10, 10]", maior["cos"] < 1e-14, True)
    # exp: até 4 quadrados (|x| <= 10 = 0,625 x 2^4); cada quadrado duplica o erro relativo
    verificar("exp: erro relativo < 2e-14 em 201 pontos de [-10, 10]", maior["exp"] < 2e-14, True)


def testes_erros():
    print("\n--- Erros ---")
    verificar_erro("sqrt(-1) lança ValueError", lambda: MyMath.sqrt(-1.0), ValueError)
    verificar_erro("cot(0) lança ValueError", lambda: MyMath.cot(0.0), ValueError)
    verificar_erro("sin com 0 termos lança ValueError", lambda: MyMath.sin(1.0, 0), ValueError)
    verificar_erro("sin com 2.5 termos lança ValueError", lambda: MyMath.sin(1.0, 2.5), ValueError)
    verificar_erro("sin com n = True lança ValueError", lambda: MyMath.sin(1.0, True), ValueError)
    verificar_erro("sin(infinito) lança ValueError", lambda: MyMath.sin(float("inf")), ValueError)
    verificar("exp(NaN) devolve NaN (sem ciclo infinito)", MyMath.exp(float("nan")) != 0, True)


def testes_leitura():
    print("\n--- Leitura dos valores no programa principal ---")
    pi = MyMath.PI
    verificar("'2,5' -> 2.5 (vírgula decimal)", interpretar_real("2,5"), 2.5)
    verificar("'-1e3' -> -1000", interpretar_real("-1e3"), -1000.0)
    verificar("'pi' -> pi", interpretar_real("pi"), pi)
    verificar("'pi/4' -> pi/4", interpretar_real("pi/4"), pi / 4)
    verificar("'-3pi/2' -> -3pi/2", interpretar_real("-3pi/2"), -3 * pi / 2)
    verificar("'2*pi' -> 2pi", interpretar_real("2*pi"), 2 * pi)
    for texto in ("abc", "pi/0", "pix", "inf", "", "2pi3"):
        verificar_erro(f"'{texto}' é recusado", lambda t=texto: interpretar_real(t), ValueError)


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
    print("=== Testes da MyMath ===")
    for grupo in (testes_series_a_mao, testes_valores_conhecidos, testes_heron, testes_reducao, testes_comparacao_math, testes_erros, testes_leitura):
        correr_grupo(grupo)
    print(f"\nResultado: {total - falhados} de {total} testes passaram.")
    return falhados


if __name__ == "__main__":
    sys.exit(1 if main() else 0)

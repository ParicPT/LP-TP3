"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 1(b) - Comparação dos resultados da MyMath com os da biblioteca math

Experiências (os resultados ficam na pasta resultados/):
  A. MyMath (N = 20) contra math para vários valores de x ......... ex1_comparacao.csv
  B. Casas decimais corretas em função do número de termos N ...... ex1_casas_decimais.csv
                                                                     ex1_erro_vs_termos.png
  C. Série "pura" contra série com redução do argumento ........... ex1_reducao.csv
                                                                     ex1_reducao.png
  D. Convergência do algoritmo de Heron ........................... ex1_heron.csv
                                                                     ex1_heron.png
  E. Tempo de cálculo de cada biblioteca .......................... ex1_tempos.csv

Medidas de precisão usadas (erro = |MyMath - math|):
  casas decimais corretas      = maior d tal que erro <= 0,5 x 10^-d
  algarismos significativos    = maior s tal que erro / |math| <= 0,5 x 10^-s
  "="                          = os dois resultados são exatamente o mesmo float
Um float (64 bits) guarda cerca de 15 a 17 algarismos significativos, por isso
nenhum dos dois resultados pode ser melhor do que isso.
"""

import csv
import math
import os
import timeit

import matplotlib
matplotlib.use("Agg")              # este programa só grava imagens (não abre janelas)
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

import MyMath

PASTA_PROGRAMA = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(PASTA_PROGRAMA, "resultados")
N = MyMath.N_TERMOS                # 20 termos nas experiências A, C e E
PI = MyMath.PI
ERRO_MINIMO_GRAFICO = 1e-17        # um erro 0 não cabe num eixo logarítmico: desenha-se aqui

# Cores (paleta categórica validada, sempre pela mesma ordem) e tinta dos textos
CORES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
TINTA = "#191919"
TINTA_SECUNDARIA = "#666666"
GRELHA = "#e7e7e7"
EIXO = "#c2c2c2"


# ---------------------------------------------------------------------------
# Medidas de precisão
# ---------------------------------------------------------------------------

def casas_decimais(valor, referencia):
    """Casas decimais corretas; None quando os dois floats são exatamente iguais."""
    erro = abs(valor - referencia)
    if erro == 0:
        return None
    return max(0, math.floor(-math.log10(2 * erro)))


def algarismos_significativos(valor, referencia):
    """Algarismos significativos corretos; None quando os dois floats são exatamente iguais."""
    erro = abs(valor - referencia)
    if erro == 0:
        return None
    if referencia == 0:
        return 0
    return max(0, math.floor(-math.log10(2 * erro / abs(referencia))))


def texto_precisao(valor):
    """Texto de uma medida de precisão: '=' quando os dois resultados são o mesmo float."""
    if valor is None:
        return "="
    return str(valor)


def algarismos_para_grafico(valor, referencia):
    """Algarismos corretos para desenhar: o caso 'iguais' fica em 17 (o máximo de um float)."""
    alg = algarismos_significativos(valor, referencia)
    if alg is None:
        return 17
    return alg


def cot_math(x):
    """A biblioteca math não tem cotangente: usa-se 1 / tan(x)."""
    return 1 / math.tan(x)


FUNCOES = {                        # nome -> (função MyMath, função math)
    "sqrt": (MyMath.sqrt, math.sqrt),
    "sin": (MyMath.sin, math.sin),
    "cos": (MyMath.cos, math.cos),
    "tan": (MyMath.tan, math.tan),
    "cot": (MyMath.cot, cot_math),
    "exp": (MyMath.exp, math.exp),
}


def calcular(nome, x, n=N):
    """Devolve (MyMath, math) para a função 'nome' no ponto x (n termos nas séries)."""
    funcao_mymath, funcao_math = FUNCOES[nome]
    if nome == "sqrt":
        return funcao_mymath(x), funcao_math(x)
    return funcao_mymath(x, n), funcao_math(x)


def gravar_csv(nome_ficheiro, cabecalho, linhas):
    """Grava uma tabela num ficheiro CSV com separador ';' e vírgula decimal (o que o Excel
    português espera): cada célula é escrita como texto, com o ponto trocado por vírgula."""
    caminho = os.path.join(PASTA, nome_ficheiro)
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.writer(f, delimiter=";")
        escritor.writerow(cabecalho)
        for linha in linhas:
            escritor.writerow([str(celula).replace(".", ",") for celula in linha])
    print(f"  -> {os.path.relpath(caminho, PASTA_PROGRAMA)}")


def preparar_eixos(ax, titulo, rotulo_x, rotulo_y):
    """Estilo comum: grelha fina e discreta, eixos cinzentos, textos em tinta neutra."""
    ax.set_title(titulo, color=TINTA, fontsize=11, loc="left")
    ax.set_xlabel(rotulo_x, color=TINTA_SECUNDARIA)
    ax.set_ylabel(rotulo_y, color=TINTA_SECUNDARIA)
    ax.grid(True, color=GRELHA, linewidth=0.8)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(EIXO)
    ax.tick_params(colors=TINTA_SECUNDARIA)


# ---------------------------------------------------------------------------
# A. MyMath (N = 20) contra math
# ---------------------------------------------------------------------------

CASOS = [   # (função, x escrito como texto, valor de x)
    ("sqrt", "2", 2.0), ("sqrt", "0.5", 0.5), ("sqrt", "10", 10.0),
    ("sqrt", "12345.6789", 12345.6789), ("sqrt", "1e-6", 1e-6), ("sqrt", "1e10", 1e10),
    ("sin", "0.5", 0.5), ("sin", "pi/6", PI / 6), ("sin", "1", 1.0), ("sin", "2", 2.0),
    ("sin", "3", 3.0), ("sin", "10", 10.0), ("sin", "100", 100.0), ("sin", "1000", 1000.0),
    ("cos", "0.5", 0.5), ("cos", "pi/3", PI / 3), ("cos", "1", 1.0), ("cos", "2", 2.0),
    ("cos", "pi/2", PI / 2), ("cos", "10", 10.0), ("cos", "100", 100.0),
    ("tan", "0.5", 0.5), ("tan", "pi/4", PI / 4), ("tan", "1", 1.0), ("tan", "1.5", 1.5),
    ("tan", "1.57", 1.57), ("tan", "pi/2", PI / 2),
    ("cot", "0.5", 0.5), ("cot", "pi/4", PI / 4), ("cot", "1", 1.0), ("cot", "3", 3.0),
    ("cot", "3.14", 3.14),
    ("exp", "-20", -20.0), ("exp", "-5", -5.0), ("exp", "-1", -1.0), ("exp", "0.5", 0.5),
    ("exp", "1", 1.0), ("exp", "2", 2.0), ("exp", "10", 10.0), ("exp", "20", 20.0),
    ("exp", "50", 50.0),
]


def experiencia_a():
    print(f"\nA. MyMath (séries com N = {N} termos) contra math")
    print(f"  {'função':<16} {'MyMath':>24} {'math':>24} {'erro abs.':>9} {'erro rel.':>9} "
          f"{'casas':>5} {'alg.':>4}")
    linhas = []
    for nome, texto_x, x in CASOS:
        valor, referencia = calcular(nome, x)
        erro = abs(valor - referencia)
        erro_rel = erro / abs(referencia)
        casas = casas_decimais(valor, referencia)
        alg = algarismos_significativos(valor, referencia)
        print(f"  {nome + '(' + texto_x + ')':<16} {valor:>24.17g} {referencia:>24.17g} "
              f"{erro:>9.1e} {erro_rel:>9.1e} {texto_precisao(casas):>5} {texto_precisao(alg):>4}")
        linhas.append([nome, texto_x, repr(x), repr(valor), repr(referencia),
                       f"{erro:.3e}", f"{erro_rel:.3e}", texto_precisao(casas), texto_precisao(alg)])
    gravar_csv("ex1_comparacao.csv", ["funcao", "x_texto", "x", "mymath", "math", "erro_abs",
                                      "erro_rel", "casas_decimais", "algarismos_signif"], linhas)


# ---------------------------------------------------------------------------
# B. Casas decimais corretas em função de N
# ---------------------------------------------------------------------------

SERIES_B = [("sin", "1", 1.0), ("cos", "1", 1.0), ("tan", "1", 1.0), ("cot", "1", 1.0),
            ("exp", "1", 1.0), ("sin", "3", 3.0)]
N_MAX_B = 20


def experiencia_b():
    print("\nB. Casas decimais corretas em função do número de termos N")
    print(f"  {'função':<8}" + "".join(f"{n:>4}" for n in range(1, N_MAX_B + 1)))
    linhas = []
    erros = {}                            # (nome, texto_x) -> lista dos erros para N = 1..20
    for nome, texto_x, x in SERIES_B:
        casas_por_n = []
        erros[(nome, texto_x)] = []
        for n in range(1, N_MAX_B + 1):
            valor, referencia = calcular(nome, x, n)
            erro = abs(valor - referencia)
            casas = casas_decimais(valor, referencia)
            casas_por_n.append(casas)
            erros[(nome, texto_x)].append(erro)
            linhas.append([nome, texto_x, n, repr(valor), repr(referencia), f"{erro:.3e}",
                           texto_precisao(casas)])
        print(f"  {nome + '(' + texto_x + ')':<8}" + "".join(f"{texto_precisao(c):>4}" for c in casas_por_n))
    gravar_csv("ex1_casas_decimais.csv",
               ["funcao", "x", "N", "mymath", "math", "erro_abs", "casas_decimais"], linhas)

    # Gráfico: erro absoluto em escala logarítmica (4 séries, para se lerem bem)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ns = list(range(1, N_MAX_B + 1))
    escolhidas = [("sin", "1"), ("cos", "1"), ("exp", "1"), ("sin", "3")]
    for i in range(len(escolhidas)):
        nome, texto_x = escolhidas[i]
        ys = [max(e, ERRO_MINIMO_GRAFICO) for e in erros[(nome, texto_x)]]
        ax.plot(ns, ys, color=CORES[i], linewidth=1.6, marker="o", markersize=4,
                label=f"{nome}({texto_x})")
    ax.set_yscale("log")
    ax.axhline(1e-16, color=TINTA_SECUNDARIA, linewidth=0.8)
    ax.text(1, 6e-17, "precisão de um float (~1e-16)", ha="left", va="top",
            fontsize=8, color=TINTA_SECUNDARIA)
    ax.set_xticks(ns)
    preparar_eixos(ax, "Mais termos, menos erro, até ao limite de um float (~1e-16)",
                   "N (número de termos da série de Taylor)", "Erro absoluto |MyMath - math|")
    ax.legend(frameon=False, fontsize=9)
    fig.text(0.01, 0.01, "Um erro igual a 0 é desenhado em 1e-17.", fontsize=7,
             color=TINTA_SECUNDARIA)
    fig.tight_layout()
    caminho = os.path.join(PASTA, "ex1_erro_vs_termos.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    print(f"  -> {os.path.relpath(caminho, PASTA_PROGRAMA)}")


# ---------------------------------------------------------------------------
# C. Porque se reduz o argumento antes de usar a série
# ---------------------------------------------------------------------------

XS_SIN = [1, 2, 3, 5, 7, 10, 15, 20, 25, 30, 40, 50, 70, 100]
XS_EXP = [-30, -25, -20, -15, -10, -5, -2, -1, 1, 2, 5, 10, 15, 20, 25, 30]


def experiencia_c():
    print("\nC. Série pura (sem redução) contra série com redução do argumento")
    linhas = []
    resultados = {"sin": [], "exp": []}
    print(f"  {'x':>6} {'sin: série N=20':>16} {'série N=60':>12} {'MyMath N=20':>12}   (erro absoluto)")
    for x in XS_SIN:
        ref = math.sin(x)
        e20 = abs(MyMath.taylor_sin(x, 20) - ref)
        e60 = abs(MyMath.taylor_sin(x, 60) - ref)
        ered = abs(MyMath.sin(x, 20) - ref)
        resultados["sin"].append((x, e20, e60, ered))
        linhas.append(["sin", x, f"{e20:.3e}", f"{e60:.3e}", f"{ered:.3e}"])
        print(f"  {x:>6} {e20:>16.1e} {e60:>12.1e} {ered:>12.1e}")
    print(f"  {'x':>6} {'exp: série N=20':>16} {'série N=60':>12} {'MyMath N=20':>12}   (erro relativo)")
    for x in XS_EXP:
        ref = math.exp(x)
        e20 = abs(MyMath.taylor_exp(x, 20) - ref) / ref
        e60 = abs(MyMath.taylor_exp(x, 60) - ref) / ref
        ered = abs(MyMath.exp(x, 20) - ref) / ref
        resultados["exp"].append((x, e20, e60, ered))
        linhas.append(["exp", x, f"{e20:.3e}", f"{e60:.3e}", f"{ered:.3e}"])
        print(f"  {x:>6} {e20:>16.1e} {e60:>12.1e} {ered:>12.1e}")
    gravar_csv("ex1_reducao.csv", ["funcao", "x", "erro_serie_N20", "erro_serie_N60",
                                   "erro_mymath_N20"], linhas)

    # Dois gráficos lado a lado (mesmo significado das cores nos dois)
    fig, eixos = plt.subplots(1, 2, figsize=(9.6, 4.0))
    rotulos = ["série pura, N = 20", "série pura, N = 60", "MyMath (com redução), N = 20"]
    for k, (nome, ax, titulo, rotulo_y) in enumerate([
            ("sin", eixos[0], "sin(x): a redução a [-pi, pi] mantém o erro em ~1e-15",
             "Erro absoluto"),
            ("exp", eixos[1], "exp(x): x / 2^m e quadrados mantêm o erro < 1e-13",
             "Erro relativo")]):
        xs = [r[0] for r in resultados[nome]]
        for i in range(3):
            ys = [max(r[i + 1], ERRO_MINIMO_GRAFICO) for r in resultados[nome]]
            ax.plot(xs, ys, color=CORES[i], linewidth=1.6, marker="o", markersize=3.5,
                    label=rotulos[i])
        ax.set_yscale("log")
        preparar_eixos(ax, titulo, "x", rotulo_y)
        ax.title.set_fontsize(9.5)
    eixos[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    caminho = os.path.join(PASTA, "ex1_reducao.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    print(f"  -> {os.path.relpath(caminho, PASTA_PROGRAMA)}")


# ---------------------------------------------------------------------------
# D. Convergência do algoritmo de Heron
# ---------------------------------------------------------------------------

VALORES_HERON = [2.0, 0.5, 10.0, 1e6, 1e-6, 1e100, 1e300]
GRAFICO_HERON = [2.0, 10.0, 1e6]


def experiencia_d():
    print("\nD. Algoritmo de Heron")
    linhas = []
    for a in VALORES_HERON:
        aproximacoes = MyMath.heron(a)
        referencia = math.sqrt(a)
        for k in range(len(aproximacoes)):
            linhas.append([repr(a), k, repr(aproximacoes[k]),
                           texto_precisao(algarismos_significativos(aproximacoes[k], referencia))])
        final = aproximacoes[-1]
        print(f"  a = {a:<8g} iterações = {len(aproximacoes) - 1:>3}   resultado = {final!r:<24} "
              f"erro relativo = {abs(final - referencia) / referencia:.1e}")
    gravar_csv("ex1_heron.csv", ["a", "iteracao", "aproximacao", "algarismos_corretos"], linhas)

    for a in (2.0, 1e6):
        print(f"  Iterações para a = {a:g}:")
        for k, x in enumerate(MyMath.heron(a)):
            print(f"    x{k:<2} = {x:<24.17g} algarismos corretos: "
                  f"{texto_precisao(algarismos_significativos(x, math.sqrt(a))):>2}")

    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for i in range(len(GRAFICO_HERON)):
        a = GRAFICO_HERON[i]
        aproximacoes = MyMath.heron(a)
        ys = [algarismos_para_grafico(x, math.sqrt(a)) for x in aproximacoes]
        ax.plot(range(len(ys)), ys, color=CORES[i], linewidth=1.6, marker="o", markersize=4,
                label=f"a = {a:g}")
    ax.set_ylim(-0.5, 18)
    ax.set_yticks([0, 3, 6, 9, 12, 15, 17])
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    preparar_eixos(ax, "Perto da raiz, cada iteração quase duplica os algarismos corretos",
                   "Iteração k", "Algarismos significativos corretos")
    ax.legend(frameon=False, fontsize=9)
    fig.text(0.01, 0.01, "17 = igual ao float de math.sqrt(a).", fontsize=7,
             color=TINTA_SECUNDARIA)
    fig.tight_layout()
    caminho = os.path.join(PASTA, "ex1_heron.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    print(f"  -> {os.path.relpath(caminho, PASTA_PROGRAMA)}")


# ---------------------------------------------------------------------------
# E. Tempo de cálculo
# ---------------------------------------------------------------------------

def experiencia_e(repeticoes=100_000):
    print(f"\nE. Tempo médio por chamada ({repeticoes} chamadas de cada)")
    casos = [("sqrt(2)", lambda: MyMath.sqrt(2.0), lambda: math.sqrt(2.0)),
             ("sin(1)", lambda: MyMath.sin(1.0), lambda: math.sin(1.0)),
             ("exp(10)", lambda: MyMath.exp(10.0), lambda: math.exp(10.0))]
    linhas = []
    for texto, f_mymath, f_math in casos:
        t_mymath = timeit.timeit(f_mymath, number=repeticoes) / repeticoes * 1e6
        t_math = timeit.timeit(f_math, number=repeticoes) / repeticoes * 1e6
        print(f"  {texto:<8} MyMath {t_mymath:6.2f} us   math {t_math:6.3f} us   "
              f"(math {t_mymath / t_math:5.0f}x mais rápida)")
        linhas.append([texto, f"{t_mymath:.3f}", f"{t_math:.4f}", f"{t_mymath / t_math:.0f}"])
    gravar_csv("ex1_tempos.csv", ["chamada", "mymath_us", "math_us", "razao"], linhas)


def main():
    os.makedirs(PASTA, exist_ok=True)
    print("=== Comparação MyMath vs math ===")
    experiencia_a()
    experiencia_b()
    experiencia_c()
    experiencia_d()
    experiencia_e()


if __name__ == "__main__":
    main()

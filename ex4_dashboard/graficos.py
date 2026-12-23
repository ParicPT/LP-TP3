"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 4 - Economics Dashboard: gráficos (ficheiros PNG)

  grafico_series     uma ou mais séries ao longo do tempo, em linhas ou em barras
  grafico_empilhado  barras empilhadas (partes positivas para cima, negativas para
                     baixo) com uma linha opcional por cima (por exemplo o total)

Regras de desenho: cores sempre pela mesma ordem e a mesma cor para a mesma
componente em todos os gráficos; grelha fina e discreta; legenda sempre que há
mais de uma série; um só eixo vertical (para comparar séries de escalas
diferentes usa-se o índice base 100, no dashboard, e não um segundo eixo).
"""

import matplotlib
matplotlib.use("Agg")                    # os gráficos são gravados em ficheiro, não mostrados
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from series import periodicidade, rotulo_data

CORES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
CORES_COMPONENTES = {"C": "#257de0", "I": "#f47230", "G": "#00b894", "X": "#f2a600",
                     "M": "#ee7fac"}
TINTA = "#191919"
TINTA_SECUNDARIA = "#666666"
GRELHA = "#e7e7e7"
EIXO = "#c2c2c2"
MAX_ROTULOS_X = 12                       # no máximo ~12 datas escritas no eixo horizontal


def formatar_numero(x, _posicao=None):
    """Números do eixo com espaço nos milhares: 308538 -> '308 538'."""
    if abs(x) >= 1000:
        return f"{x:,.0f}".replace(",", " ")
    if x == int(x):
        return f"{x:.0f}"
    return f"{x:.1f}"


def preparar_eixos(ax, titulo, rotulo_y, subtitulo=None):
    ax.set_title(titulo, color=TINTA, fontsize=11, loc="left", pad=18 if subtitulo else 6)
    if subtitulo:
        ax.text(0, 1.02, subtitulo, transform=ax.transAxes, fontsize=8.5,
                color=TINTA_SECUNDARIA, va="bottom")
    ax.set_ylabel(rotulo_y, color=TINTA_SECUNDARIA)
    ax.grid(True, axis="y", color=GRELHA, linewidth=0.8)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(EIXO)
    ax.tick_params(colors=TINTA_SECUNDARIA, labelsize=8.5)
    ax.yaxis.set_major_formatter(FuncFormatter(formatar_numero))


def rotulos_eixo_x(ax, datas, tipo):
    """Escreve no eixo horizontal só algumas datas, igualmente espaçadas."""
    passo = max(1, (len(datas) + MAX_ROTULOS_X - 1) // MAX_ROTULOS_X)
    posicoes = list(range(0, len(datas), passo))
    ax.set_xticks(posicoes)
    ax.set_xticklabels([rotulo_data(datas[i], tipo) for i in posicoes])
    ax.set_xlim(-0.7, len(datas) - 0.3)


def gravar(fig, ficheiro):
    fig.tight_layout()
    fig.savefig(ficheiro, dpi=150, bbox_inches="tight")     # "tight": inclui a legenda de fora
    plt.close(fig)
    return ficheiro


def grafico_series(lista_series, titulo, rotulo_y, ficheiro, tipo="linhas", subtitulo=None):
    """Uma ou mais séries (no máximo 6) num só gráfico de linhas ou de barras.

    As séries são postas sobre a união das suas datas; uma data em que uma série
    não tem valor fica em branco (a linha interrompe-se).
    """
    todas = set()
    for s in lista_series:
        todas |= set(s["datas"])
    datas = sorted(todas)
    posicao = {datas[i]: i for i in range(len(datas))}       # data -> posição no eixo
    tipo_datas = periodicidade(lista_series[0])
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    largura = 0.8 / len(lista_series)
    for k in range(len(lista_series)):
        s = lista_series[k]
        xs = [posicao[d] for d in s["datas"]]
        ys = [v if v is not None else float("nan") for v in s["valores"]]
        if tipo == "barras":
            deslocamento = (k - (len(lista_series) - 1) / 2) * largura
            ax.bar([x + deslocamento for x in xs], ys, width=largura * 0.9, color=CORES[k],
                   label=s["nome"])
        else:
            ax.plot(xs, ys, color=CORES[k], linewidth=1.8, marker="o", markersize=3,
                    label=s["nome"])
    if tipo == "barras":
        ax.axhline(0, color=EIXO, linewidth=0.8)
    rotulos_eixo_x(ax, datas, tipo_datas)
    preparar_eixos(ax, titulo, rotulo_y, subtitulo)
    if len(lista_series) > 3:            # muitas séries: legenda por baixo, fora das linhas
        ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.1),
                  ncol=3)
    elif len(lista_series) > 1:
        ax.legend(frameon=False, fontsize=8, loc="best")
    return gravar(fig, ficheiro)


def grafico_empilhado(datas, partes, cores, titulo, rotulo_y, ficheiro, linha=None,
                      subtitulo=None):
    """Barras empilhadas: em cada data, as partes positivas sobem a partir de 0 e as
    negativas descem a partir de 0 (assim importações e contributos negativos ficam
    abaixo do eixo). 'linha' = (nome, valores) desenha um total por cima, a preto.

    partes: lista de (nome, valores) pela ordem de empilhamento; cores: lista de cores.
    """
    tipo_datas = "anual" if all(d.endswith("-12-31") for d in datas) else "outra"
    xs = list(range(len(datas)))
    positivos = [0.0] * len(datas)
    negativos = [0.0] * len(datas)
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    for k in range(len(partes)):
        nome, valores = partes[k]
        bases = []
        alturas = []
        for i in range(len(datas)):
            v = valores[i] if valores[i] is not None else 0.0
            if v >= 0:
                bases.append(positivos[i])
                positivos[i] += v
            else:
                bases.append(negativos[i])
                negativos[i] += v
            alturas.append(v)
        ax.bar(xs, alturas, bottom=bases, width=0.75, color=cores[k], edgecolor="white",
               linewidth=0.6, label=nome)
    ax.axhline(0, color=TINTA_SECUNDARIA, linewidth=0.8)
    if linha is not None:
        nome, valores = linha
        ys = [v if v is not None else float("nan") for v in valores]
        ax.plot(xs, ys, color=TINTA, linewidth=1.6, marker="o", markersize=3.5, label=nome)
    rotulos_eixo_x(ax, datas, tipo_datas)
    preparar_eixos(ax, titulo, rotulo_y, subtitulo)
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper left")
    return gravar(fig, ficheiro)

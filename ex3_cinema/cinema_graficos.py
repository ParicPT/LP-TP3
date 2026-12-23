"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 3 - Gráficos da ocupação (matplotlib)

  desenhar_sessao      mapa dos lugares de uma sessão (como no TP2)
  desenhar_centro      mapa das sessões de todas as salas numa só figura
  desenhar_resumo      ocupação (%) e receita (€) por sala e sessão, lado a lado
Todas as funções mostram a figura numa janela ou, se receberem 'ficheiro',
gravam-na em PNG.
"""

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from cinema_config import SESSOES
from cinema_centro import ocupacao_sessao, receita_sessao, resumo_sala
from cinema_sala import LIVRE, OCUPADO, letras_lugares

# Cores: as do TP2 para os lugares; uma cor por sessão (sempre pela mesma ordem)
COR_LIVRE = "#e1e0d9"
COR_OCUPADO = "#2a78d6"
COR_SEPARADOR = "#ffffff"
CORES_SESSOES = ["#257de0", "#f47230", "#00b894"]
TINTA = "#191919"
TINTA_SECUNDARIA = "#666666"
GRELHA = "#e7e7e7"
EIXO = "#c2c2c2"
MAPA_CORES = ListedColormap([COR_LIVRE, COR_OCUPADO])


def terminar(fig, ficheiro):
    """Mostra a figura numa janela ou grava-a em PNG."""
    if ficheiro is None:
        plt.show()
    else:
        fig.savefig(ficheiro, dpi=150, bbox_inches="tight")
        plt.close(fig)


def pintar_lugares(ax, matriz, letras_visiveis=True):
    """Desenha a matriz de uma sessão: um quadrado por lugar, com linhas brancas a separar."""
    filas = len(matriz)
    lugares = len(matriz[0])
    ax.imshow(matriz, cmap=MAPA_CORES, vmin=LIVRE, vmax=OCUPADO)
    for x in range(1, lugares):
        ax.axvline(x - 0.5, color=COR_SEPARADOR, linewidth=1.5)
    for y in range(1, filas):
        ax.axhline(y - 0.5, color=COR_SEPARADOR, linewidth=1.5)
    ax.plot([0, lugares - 1], [-1.2, -1.2], color=TINTA_SECUNDARIA, linewidth=3,
            solid_capstyle="round")                       # o ecrã, por cima da fila 1
    ax.set_ylim(filas - 0.5, -1.8)
    if letras_visiveis:
        ax.set_xticks(range(lugares))
        ax.set_xticklabels(list(letras_lugares(lugares)), fontsize=7)
        ax.set_yticks(range(filas))
        ax.set_yticklabels(range(1, filas + 1), fontsize=7)
    else:
        ax.set_xticks([])
        ax.set_yticks([])
    ax.tick_params(length=0, colors=TINTA_SECUNDARIA)
    for lado in ("top", "right", "bottom", "left"):
        ax.spines[lado].set_visible(False)


def desenhar_sessao(sala, hora, ficheiro=None):
    """Mapa dos lugares de uma sessão (modo gráfico da opção 1)."""
    matriz = sala["sessoes"][hora]
    ocupados, total, taxa = ocupacao_sessao(sala, hora)
    largura = 2.5 + 0.32 * sala["lugares"]
    altura = 2.2 + 0.32 * sala["filas"]
    fig, ax = plt.subplots(figsize=(largura, altura))
    pintar_lugares(ax, matriz)
    ax.set_title(f"{sala['nome']}, sessão das {hora}\n{ocupados} de {total} lugares ocupados "
                 f"({taxa:.1f} %)", color=TINTA, fontsize=10)
    ax.legend(handles=[Patch(color=COR_LIVRE, label="Livre"),
                       Patch(color=COR_OCUPADO, label="Ocupado")],
              loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=2, frameon=False,
              fontsize=8)
    fig.tight_layout()
    terminar(fig, ficheiro)


def desenhar_centro(centro, ficheiro=None):
    """Uma figura com o mapa de todas as sessões: uma linha por sala, uma coluna por hora."""
    fig, eixos = plt.subplots(len(centro), len(SESSOES), figsize=(9, 2.6 * len(centro)),
                              squeeze=False)
    for i in range(len(centro)):
        sala = centro[i]
        for j in range(len(SESSOES)):
            hora = SESSOES[j]
            ax = eixos[i][j]
            pintar_lugares(ax, sala["sessoes"][hora], letras_visiveis=False)
            ocupados, total, taxa = ocupacao_sessao(sala, hora)
            ax.set_title(f"{sala['nome']} · {hora}\n{ocupados}/{total} ({taxa:.0f} %)",
                         color=TINTA, fontsize=8)
    fig.suptitle("Ocupação de todas as sessões (azul = ocupado)", color=TINTA, fontsize=11)
    fig.tight_layout()
    terminar(fig, ficheiro)


def estilo(ax, titulo, rotulo_y):
    ax.set_title(titulo, color=TINTA, fontsize=10, loc="left")
    ax.set_ylabel(rotulo_y, color=TINTA_SECUNDARIA)
    ax.grid(True, axis="y", color=GRELHA, linewidth=0.8)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(EIXO)
    ax.tick_params(colors=TINTA_SECUNDARIA)


def desenhar_resumo(centro, ficheiro=None):
    """Ocupação (%) por sala e sessão (barras lado a lado) e receita (€) por sala, empilhada
    por sessão, com o total de cada sala por cima da barra."""
    nomes = [f"Sala {sala['numero']}" for sala in centro]
    posicoes = list(range(len(centro)))
    largura = 0.26
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))

    for j in range(len(SESSOES)):
        hora = SESSOES[j]
        xs = [p + (j - 1) * largura for p in posicoes]
        taxas = [ocupacao_sessao(sala, hora)[2] for sala in centro]
        ax1.bar(xs, taxas, width=largura * 0.92, color=CORES_SESSOES[j], label=hora)
    ax1.set_xticks(posicoes)
    ax1.set_xticklabels(nomes)
    ax1.set_ylim(0, 100)
    estilo(ax1, "Taxa de ocupação por sala e sessão", "Lugares ocupados (%)")
    ax1.legend(frameon=False, fontsize=8, title="Sessão", title_fontsize=8)

    bases = [0.0] * len(centro)
    for j in range(len(SESSOES)):
        hora = SESSOES[j]
        receitas = [receita_sessao(sala, hora) for sala in centro]
        ax2.bar(posicoes, receitas, width=0.55, bottom=bases, color=CORES_SESSOES[j],
                edgecolor="white", linewidth=1, label=hora)
        bases = [bases[k] + receitas[k] for k in range(len(centro))]
    for k in range(len(centro)):
        total = resumo_sala(centro[k])[3]
        ax2.text(posicoes[k], bases[k], f"{total:.2f} €", ha="center",
                 va="bottom", fontsize=8, color=TINTA)
    ax2.set_xticks(posicoes)
    ax2.set_xticklabels(nomes)
    ax2.set_ylim(0, max(bases + [1]) * 1.15)
    estilo(ax2, "Receita por sala (empilhada por sessão)", "Receita (€)")
    fig.tight_layout()
    terminar(fig, ficheiro)

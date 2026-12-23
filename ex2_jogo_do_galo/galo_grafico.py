"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 2 - Jogo do Galo 2.0: modo gráfico (matplotlib)

A função desenhar_tabuleiro é a do TP2, com uma alteração: pode gravar a imagem
num ficheiro PNG (parâmetro 'ficheiro') em vez de a mostrar numa janela. As
imagens do relatório foram feitas assim.
"""

import matplotlib.pyplot as plt

# Cores do modo gráfico (as do TP2)
COR_X = "#2a78d6"
COR_O = "#eb6834"
COR_GRELHA = "#52514e"
COR_LINHA_VENCEDORA = "#0b0b0b"


def desenhar_tabuleiro(tabuleiro, combinacao, titulo, ficheiro=None):
    """Desenha o tabuleiro com matplotlib e, se existir, a linha vencedora.

    A casa (linha, coluna) tem centro no ponto x = coluna + 0.5 e
    y = 2.5 - linha (o y cresce para cima, por isso a linha 0 fica em cima,
    tal como na consola). Se 'ficheiro' for um caminho, grava a figura em PNG;
    caso contrário mostra-a numa janela (plt.show).
    """
    fig, ax = plt.subplots(figsize=(4, 4.3))

    # Grelha do tabuleiro: 2 linhas verticais e 2 horizontais
    for k in (1, 2):
        ax.plot([k, k], [0, 3], color=COR_GRELHA, linewidth=3, solid_capstyle="round")
        ax.plot([0, 3], [k, k], color=COR_GRELHA, linewidth=3, solid_capstyle="round")

    # Símbolos: X = dois segmentos cruzados ; O = circunferência
    for linha in range(3):
        for coluna in range(3):
            x = coluna + 0.5
            y = 2.5 - linha
            if tabuleiro[linha][coluna] == "X":
                ax.plot([x - 0.28, x + 0.28], [y - 0.28, y + 0.28],
                        color=COR_X, linewidth=6, solid_capstyle="round")
                ax.plot([x - 0.28, x + 0.28], [y + 0.28, y - 0.28],
                        color=COR_X, linewidth=6, solid_capstyle="round")
            elif tabuleiro[linha][coluna] == "O":
                ax.add_patch(plt.Circle((x, y), 0.3, fill=False, color=COR_O, linewidth=6))

    # Linha vencedora: do centro da 1.ª casa ao centro da 3.ª, prolongada 0.35 para cada lado
    if combinacao is not None:
        l1, c1 = combinacao[0]
        l3, c3 = combinacao[2]
        dx = (c3 - c1) / 2           # -1, 0 ou 1: sentido do segmento no eixo x
        dy = (l1 - l3) / 2           # -1, 0 ou 1: sentido no eixo y (invertido)
        x_ini, y_ini = c1 + 0.5 - 0.35 * dx, 2.5 - l1 - 0.35 * dy
        x_fim, y_fim = c3 + 0.5 + 0.35 * dx, 2.5 - l3 + 0.35 * dy
        ax.plot([x_ini, x_fim], [y_ini, y_fim], color=COR_LINHA_VENCEDORA,
                linewidth=4, alpha=0.75, solid_capstyle="round")

    ax.set_xlim(-0.1, 3.1)
    ax.set_ylim(-0.1, 3.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo)
    if ficheiro is None:
        plt.show()
    else:
        fig.savefig(ficheiro, dpi=150, bbox_inches="tight")
        plt.close(fig)

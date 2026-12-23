"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 4 - Economics Dashboard: página HTML com os resultados (opcional (iii))

Cada análise feita no dashboard acrescenta uma "secção" (dicionário com título,
parágrafos, imagens PNG e uma tabela). No fim, gerar_pagina escreve um ficheiro
index.html na pasta dos resultados, que se abre diretamente num browser. As
imagens são referidas pelo nome do ficheiro, por isso a página e os PNG têm de
ficar na mesma pasta.
"""

import html
import os
from datetime import datetime

ESTILO = """
body { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; color: #191919;
       max-width: 980px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }
h1 { font-size: 1.6rem; margin-bottom: 0.2rem; }
h2 { font-size: 1.2rem; margin-top: 2.2rem; border-bottom: 1px solid #e7e7e7; padding-bottom: .3rem; }
.nota { color: #666666; font-size: .9rem; }
img { max-width: 100%; border: 1px solid #e7e7e7; margin: .6rem 0; }
table { border-collapse: collapse; font-size: .85rem; margin: .6rem 0 1rem; }
th, td { padding: .25rem .6rem; border-bottom: 1px solid #e7e7e7; text-align: right; }
th:first-child, td:first-child { text-align: left; }
th { color: #666666; font-weight: 600; }
"""


def nova_seccao(titulo, paragrafos=None, imagens=None, tabela=None):
    """Cria uma secção. tabela = (cabecalho, linhas), com as células já em texto."""
    return {"titulo": titulo, "paragrafos": paragrafos or [], "imagens": imagens or [],
            "tabela": tabela}


def tabela_html(cabecalho, linhas):
    partes = ["<table>", "<tr>" + "".join(f"<th>{html.escape(str(c))}</th>" for c in cabecalho)
              + "</tr>"]
    for linha in linhas:
        partes.append("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in linha)
                      + "</tr>")
    partes.append("</table>")
    return "\n".join(partes)


def gerar_pagina(seccoes, origens, pasta):
    """Escreve pasta/index.html com todas as secções; devolve o caminho do ficheiro."""
    agora = datetime.now().strftime("%Y-%m-%d %H:%M")
    corpo = ["<h1>Economics Dashboard - Banco de Portugal (BPstat)</h1>",
             f"<p class='nota'>Página gerada em {agora}. Dados lidos de: "
             f"{html.escape(', '.join(origens)) or '(nenhum)'}.</p>"]
    for seccao in seccoes:
        corpo.append(f"<h2>{html.escape(seccao['titulo'])}</h2>")
        for paragrafo in seccao["paragrafos"]:
            corpo.append(f"<p>{html.escape(paragrafo)}</p>")
        for imagem in seccao["imagens"]:
            nome = os.path.basename(imagem)
            corpo.append(f"<img src='{html.escape(nome)}' alt='{html.escape(seccao['titulo'])}'>")
        if seccao["tabela"] is not None:
            corpo.append(tabela_html(*seccao["tabela"]))
    pagina = ("<!DOCTYPE html>\n<html lang='pt'>\n<head>\n<meta charset='utf-8'>\n"
              "<title>Economics Dashboard</title>\n"
              f"<style>{ESTILO}</style>\n</head>\n<body>\n" + "\n".join(corpo)
              + "\n</body>\n</html>\n")
    caminho = os.path.join(pasta, "index.html")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(pagina)
    return caminho

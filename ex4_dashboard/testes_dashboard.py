"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 4 - Testes automáticos do Economics Dashboard

Inclui a leitura por endereço URL: os testes arrancam um pequeno servidor web
local (http.server) que serve a pasta dados/ e imita as respostas da API do BPstat,
para testar o código de leitura por URL sem depender da Internet.
"""

import http.server
import json
import math
import os
import statistics
import sys
import tempfile
import threading

import analises
import dashboard
import graficos
import leitura
import pagina_html
import series as S

PASTA = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(PASTA, "dados")
total = 0
falhados = 0


def verificar(descricao, obtido, esperado):
    global total, falhados
    total += 1
    if obtido == esperado:
        print(f"  ok    {descricao}")
    else:
        falhados += 1
        print(f"  FALHA {descricao} (obtido {obtido!r}, esperado {esperado!r})")


def verificar_proximo(descricao, obtido, esperado, tolerancia):
    verificar(descricao, abs(obtido - esperado) <= tolerancia, True)


def testes_numeros_e_datas():
    print("\n--- Números e datas ---")
    casos = [("1 234,5", 1234.5), ("1.234,5", 1234.5), ("1,234.5", 1234.5), ("2,5", 2.5),
             ("308538.234", 308538.234), ("-371,648", -371.648), ("1.234.567", 1234567.0),
             ("\u00a0308\u00a0538,2", 308538.2), ("", None), ("n.d.", None), ("-", None)]
    for texto, esperado in casos:
        verificar(f"número '{texto}' -> {esperado}", leitura.interpretar_numero(texto), esperado)
    try:
        leitura.interpretar_numero("abc")
        verificar("'abc' não é um número", "aceite", "ValueError")
    except ValueError:
        verificar("'abc' não é um número", "ValueError", "ValueError")
    datas = [("2025", "2025-12-31"), ("2025-12-31", "2025-12-31"), ("31-12-2025", "2025-12-31"),
             ("31/12/2025", "2025-12-31"), ("2024-02", "2024-02-29"), ("02/2023", "2023-02-28"),
             ("2025T3", "2025-09-30"), ("3T 2025", "2025-09-30"), ("2025 Q1", "2025-03-31"),
             ("T4 2024", "2024-12-31"), ("set 2025", "2025-09-30"), ("dez-2024", "2024-12-31"),
             ("2025-13", None), ("31/02/2025", None), ("abc", None), ("12345", None)]
    for texto, esperado in datas:
        verificar(f"data '{texto}' -> {esperado}", leitura.interpretar_data(texto), esperado)


def testes_csv():
    print("\n--- Leitura de CSV (três arrumações da tabela) ---")
    series = leitura.carregar(os.path.join(DADOS, "pib_otica_despesa_anual.csv"))
    verificar("ficheiro do PIB: 6 séries", len(series), 6)
    pib = series[0]
    verificar("PIB: código 12518356", pib["codigo"], "12518356")
    verificar("PIB: unidade lida da linha 'Unidade: ...'", pib["unidade"], "Milhões de euros")
    verificar("PIB: 31 anos, de 1995 a 2025", (len(pib["datas"]), pib["datas"][0], pib["datas"][-1]),
              (31, "1995-12-31", "2025-12-31"))
    verificar("PIB 2025 = 308538.234 (vírgula decimal)", pib["valores"][-1], 308538.234)
    larga = ("Data,Série A,Série B\n2020,1.5,10\n2021,2.5,\n2022,3.5,30\nNota: dados fictícios\n")
    a, b = leitura.ler_csv(larga, "teste")
    verificar("CSV com ',' e ponto decimal: série A", a["valores"], [1.5, 2.5, 3.5])
    verificar("valor em falta fica None e a nota de rodapé é ignorada", b["valores"],
              [10.0, None, 30.0])
    com_estado = "Data;PIB;Estado\n2023;100,5;F\n2024;110,0;P\n"
    lidas = leitura.ler_csv(com_estado, "teste")
    verificar("coluna de texto (estado F/P) não vira série", [s["nome"] for s in lidas], ["PIB"])
    transposta = "Série;2021;2022;2023\nExportações;10;20;30\nImportações;5;6;7\n"
    lidas = leitura.ler_csv(transposta, "teste")
    verificar("tabela transposta: 2 séries com 3 anos",
              [(s["nome"], s["valores"]) for s in lidas],
              [("Exportações", [10.0, 20.0, 30.0]), ("Importações", [5.0, 6.0, 7.0])])
    longa = ("Série: PIB trimestral\nData;Valor\n2025T1;10\n2025T2;11\n2025T3;12\n")
    lidas = leitura.ler_csv(longa, "teste")
    verificar("tabela longa (Data;Valor) com o nome na linha 'Série:'",
              (lidas[0]["nome"], lidas[0]["datas"], S.periodicidade(lidas[0])),
              ("PIB trimestral", ["2025-03-31", "2025-06-30", "2025-09-30"], "trimestral"))
    longa2 = "Data;Série;Valor\n2024;X;1\n2024;M;2\n2025;X;3\n2025;M;4\n"
    lidas = leitura.ler_csv(longa2, "teste")
    verificar("tabela longa com coluna Série: 2 séries", [(s["nome"], s["valores"]) for s in lidas],
              [("X", [1.0, 3.0]), ("M", [2.0, 4.0])])
    try:
        leitura.ler_csv("isto não tem datas\nnem números\n", "teste")
        verificar("ficheiro sem dados lança ErroLeitura", "aceite", "ErroLeitura")
    except leitura.ErroLeitura:
        verificar("ficheiro sem dados lança ErroLeitura", "ErroLeitura", "ErroLeitura")


def testes_jsonstat():
    print("\n--- Leitura de JSON-stat (formato da API do BPstat) ---")
    via_json = leitura.carregar(os.path.join(DADOS, "bpstat_pib_despesa_api.json"))
    verificar("JSON-stat do BPstat: 9 séries", len(via_json), 9)
    via_csv = leitura.carregar(os.path.join(DADOS, "pib_otica_despesa_anual.csv"))
    por_codigo = {s["codigo"]: s for s in via_json}
    iguais = all(por_codigo[s["codigo"]]["valores"] == s["valores"] for s in via_csv)
    verificar("valores do JSON-stat iguais aos do CSV, série a série", iguais, True)
    verificar("nome vindo de extension.series", por_codigo["12518324"]["nome"],
              "PIB a preços de mercado, dados anuais encadeados em volume")
    pequeno = {"version": "2.0", "class": "dataset", "id": ["pais", "reference_date"],
               "size": [2, 3], "role": {"time": ["reference_date"]},
               "dimension": {"pais": {"label": "País", "category": {
                   "index": ["PT", "ES"], "label": {"PT": "Portugal", "ES": "Espanha"}}},
                   "reference_date": {"category": {"index": ["2021", "2022", "2023"]}}},
               "value": [1, 2, 3, 4, None, 6]}
    lidas = leitura.ler_jsonstat(json.dumps(pequeno), "teste")
    verificar("JSON-stat com 'value' em lista: índice = país x 3 + ano",
              [(s["nome"], s["valores"]) for s in lidas],
              [("Portugal", [1.0, 2.0, 3.0]), ("Espanha", [4.0, 6.0])])


def testes_series():
    print("\n--- Operações sobre séries ---")
    s = S.criar_serie("t", [("2022-12-31", 4.0), ("2020-12-31", 1.0), ("2021-12-31", 2.0),
                            ("2022-12-31", 8.0)])
    verificar("criar_serie ordena e fica com o último valor de uma data repetida",
              (s["datas"], s["valores"]), (["2020-12-31", "2021-12-31", "2022-12-31"],
                                           [1.0, 2.0, 8.0]))
    verificar("filtrar_periodo(2021, 2022)", S.filtrar_periodo(s, 2021, 2022)["valores"], [2.0, 8.0])
    verificar("taxa de variação anual", S.taxa_variacao(s)["valores"], [100.0, 300.0])
    trimestral = S.criar_serie("q", [(f"{a}-{m:02d}-{d}", v) for a, m, d, v in
                                     [(2024, 3, 31, 100), (2024, 6, 30, 101), (2024, 9, 30, 102),
                                      (2024, 12, 31, 103), (2025, 3, 31, 110)]])
    verificar("série trimestral: variação homóloga compara com 4 trimestres antes",
              [round(v, 6) for v in S.taxa_variacao(trimestral)["valores"]], [10.0])
    m = S.media_movel(S.criar_serie("m", [(f"{2000 + i}-12-31", v) for i, v in
                                          enumerate([1, 2, 3, None, 5, 6, 7])]), 3)
    verificar("média móvel de 3 (None quando falta um valor na janela)", m["valores"],
              [2.0, None, None, None, 6.0])
    valores = [3.0, 7.0, 1.0, 9.0, 5.0]
    e = S.estatisticas(S.criar_serie("e", [(f"{2001 + i}-12-31", v) for i, v in enumerate(valores)]))
    verificar("estatísticas: mínimo e máximo com a data", (e["minimo"], e["maximo"]),
              (("2003-12-31", 1.0), ("2004-12-31", 9.0)))
    verificar_proximo("estatísticas: média = 5", e["media"], 5.0, 1e-12)
    verificar_proximo("desvio-padrão igual ao do módulo statistics", e["desvio_padrao"],
                      statistics.stdev(valores), 1e-12)
    verificar_proximo("TMCA de 3 para 5 em 4 anos", e["tmca"], 100 * ((5 / 3) ** 0.25 - 1), 1e-9)
    a = S.criar_serie("a", [("2020-12-31", 1), ("2021-12-31", 2), ("2022-12-31", 3)])
    b = S.criar_serie("b", [("2021-12-31", 20), ("2022-12-31", None), ("2023-12-31", 40)])
    verificar("alinhar: só as datas em que as duas séries têm valor", S.alinhar([a, b]),
              (["2021-12-31"], [[2], [20]]))


def testes_analises():
    print("\n--- Análises económicas ---")
    series = leitura.carregar(os.path.join(DADOS, "bpstat_pib_despesa_api.json"))
    comp = analises.identificar_componentes(series)
    verificar("identifica PIB, C, I, G, X e M pelo nome (códigos BPstat)",
              {p: comp[p]["codigo"] for p in comp},
              {"PIB": "12518356", "C": "12518358", "I": "12518348", "G": "12518359",
               "X": "12518352", "M": "12518343"})
    linhas = analises.pib_otica_despesa(comp)
    verificar("PIB na ótica da despesa: 31 anos", len(linhas), 31)
    verificar("D = C + I + G + X - M é igual ao PIB publicado em todos os anos (< 0,001 M€)",
              max(abs(l["diferenca"]) for l in linhas) < 1e-3, True)
    verificar("a soma dos pesos (M com sinal -) é 100 % em todos os anos",
              all(abs(sum(l["peso_" + p] for p in analises.PAPEIS) - 100) < 1e-9 for l in linhas),
              True)
    verificar("a soma dos contributos é o crescimento do PIB em todos os anos",
              all(abs(sum(l["contributo_" + p] for p in analises.PAPEIS) - l["crescimento_pib"])
                  < 1e-9 for l in linhas[1:]), True)
    verificar_proximo("crescimento nominal do PIB em 2025 = 5,97 %", linhas[-1]["crescimento_pib"],
                      5.97, 0.005)
    papeis = analises.identificar_componentes(series, ["PIB", "PIB_VOLUME"])
    defl = analises.deflator_pib(papeis["PIB"], papeis["PIB_VOLUME"])
    em_2021 = [l for l in defl if l["data"].startswith("2021")][0]
    verificar_proximo("deflator = 100 no ano de referência (2021)", em_2021["deflator"], 100.0, 1e-9)
    verificar("(1 + nominal) = (1 + real) x (1 + preços) em todos os anos",
              all(abs((1 + l["cresc_nominal"] / 100) - (1 + l["cresc_real"] / 100)
                      * (1 + l["cresc_precos"] / 100)) < 1e-12 for l in defl[1:]), True)
    verificar_proximo("crescimento real em 2020 = -8,2 %", [l for l in defl if l["data"].startswith(
        "2020")][0]["cresc_real"], -8.2, 0.05)
    inv = analises.identificar_componentes(series, ["I", "FBCF", "VE"])
    dec = analises.decompor_investimento(inv["I"], inv["FBCF"], inv["VE"])
    verificar("objetos de valor = FBC - FBCF - VE (positivos e pequenos em todos os anos)",
              all(0 < l["objetos_valor"] < 0.01 * l["FBC"] for l in dec), True)


class ServidorTeste(http.server.SimpleHTTPRequestHandler):
    """Serve a pasta dados/ e imita os dois pedidos da API do BPstat usados pelo programa."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DADOS, **kwargs)

    def log_message(self, *args):
        pass                                                   # sem mensagens na consola

    def responder_json(self, objeto):
        corpo = json.dumps(objeto).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path.startswith("/data/v1/series/"):
            pedidas = self.path.split("series_ids=")[1].split("&")[0].split(",")
            self.responder_json([{"id": int(i), "domain_ids": [54],
                                  "dataset_id": "ce3e4e50cda325537eff729ef64037cd"}
                                 for i in pedidas])
        elif self.path.startswith("/data/v1/domains/54/datasets/"):
            with open(os.path.join(DADOS, "bpstat_pib_despesa_api.json"), encoding="utf-8") as f:
                self.responder_json(json.load(f))
        else:
            super().do_GET()


def testes_url():
    print("\n--- Leitura por endereço URL (servidor local) ---")
    servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), ServidorTeste)
    porta = servidor.server_address[1]
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{porta}/pib_otica_despesa_anual.csv"
        por_url = leitura.carregar(url)
        local = leitura.carregar(os.path.join(DADOS, "pib_otica_despesa_anual.csv"))
        verificar("CSV lido por URL = CSV lido do disco",
                  [s["valores"] for s in por_url], [s["valores"] for s in local])
        verificar("origem de uma série lida por URL = nome do ficheiro", por_url[0]["origem"],
                  "pib_otica_despesa_anual.csv")
        original = leitura.API_BPSTAT
        leitura.API_BPSTAT = f"http://127.0.0.1:{porta}/data/v1"
        try:
            enderecos = leitura.url_series_bpstat([12518356, 12518358], 1995)
            verificar("pelos números das séries: 1 endereço de dataset com as 2 séries",
                      (len(enderecos), "series_ids=12518356,12518358" in enderecos[0],
                       "obs_since=1995-01-01" in enderecos[0]), (1, True, True))
            verificar("o dataset da API é lido (JSON-stat)", len(leitura.carregar(enderecos[0])), 9)
        finally:
            leitura.API_BPSTAT = original
        try:
            leitura.carregar(f"http://127.0.0.1:{porta}/nao_existe.csv")
            verificar("endereço inexistente lança ErroLeitura", "aceite", "ErroLeitura")
        except leitura.ErroLeitura:
            verificar("endereço inexistente lança ErroLeitura", "ErroLeitura", "ErroLeitura")
    finally:
        servidor.shutdown()


def testes_saidas():
    print("\n--- Funções auxiliares, gráficos e página HTML ---")
    verificar("lista '1,3-5' -> [1, 3, 4, 5]", dashboard.interpretar_lista("1,3-5", 6), [1, 3, 4, 5])
    for texto in ("0", "7", "a", "2-x", ""):
        try:
            dashboard.interpretar_lista(texto, 6)
            verificar(f"lista '{texto}' é recusada", "aceite", "recusada")
        except ValueError:
            verificar(f"lista '{texto}' é recusada", "recusada", "recusada")
    verificar("número na consola com espaço nos milhares", dashboard.numero(308538.234), "308 538.2")
    verificar("sem '-0.000' para valores quase nulos", dashboard.numero(-1e-9, 3), "0.000")
    verificar("número no CSV com vírgula decimal", dashboard.numero_csv(308538.234), "308538,234")
    verificar("nome de ficheiro sem acentos", dashboard.nome_ficheiro("Exportações de bens"),
              "exportacoes_de_bens")
    series = leitura.carregar(os.path.join(DADOS, "pib_nominal_e_volume.csv"))
    with tempfile.TemporaryDirectory() as pasta:
        png1 = graficos.grafico_series(series, "Teste", "M€", os.path.join(pasta, "a.png"))
        png2 = graficos.grafico_empilhado(series[0]["datas"], [("A", series[0]["valores"]),
                                                               ("B", [-v for v in series[1]["valores"]])],
                                          graficos.CORES[:2], "Teste", "M€",
                                          os.path.join(pasta, "b.png"))
        verificar("gráficos gravados em PNG (ficheiros não vazios)",
                  (os.path.getsize(png1) > 1000, os.path.getsize(png2) > 1000), (True, True))
        seccao = pagina_html.nova_seccao("PIB & <teste>", ["texto"], [png1], (["a"], [["1"]]))
        caminho = pagina_html.gerar_pagina([seccao], ["ficheiro.csv"], pasta)
        with open(caminho, encoding="utf-8") as f:
            texto = f.read()
        verificar("página HTML: título escapado, imagem e tabela",
                  ("PIB &amp; &lt;teste&gt;" in texto, "<img src='a.png'" in texto, "<table>" in texto),
                  (True, True, True))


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
    print("=== Testes do Economics Dashboard ===")
    for grupo in (testes_numeros_e_datas, testes_csv, testes_jsonstat, testes_series, testes_analises, testes_url, testes_saidas):
        correr_grupo(grupo)
    print(f"\nResultado: {total - falhados} de {total} testes passaram.")
    return falhados


if __name__ == "__main__":
    sys.exit(1 if main() else 0)

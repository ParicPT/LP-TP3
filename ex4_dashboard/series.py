"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 4 - Economics Dashboard: estrutura de dados das séries temporais

Uma série temporal é guardada num dicionário com duas listas paralelas:

    {"nome": "PIB a preços de mercado a preços correntes, valores anuais",
     "codigo": "12518356",            # número da série no BPstat (pode ficar vazio)
     "unidade": "Milhões de euros",
     "origem": "pib_otica_despesa_anual.csv",
     "datas": ["1995-12-31", "1996-12-31", ...],     # ordenadas, sem repetições
     "valores": [89028.557, 94351.591, ...]}         # float ou None (valor em falta)

As datas são texto no formato ISO (AAAA-MM-DD, o último dia do período): assim
ficam ordenadas cronologicamente quando se ordena o texto, e uma data identifica o
mesmo período em todas as séries, o que permite alinhá-las.

Este módulo tem as operações sobre séries: criar, filtrar por período, alinhar
várias séries, taxa de variação, média móvel e estatísticas descritivas.
"""

import math

TRIMESTRES = {3: "T1", 6: "T2", 9: "T3", 12: "T4"}


def criar_serie(nome, pontos, codigo="", unidade="", origem=""):
    """Cria uma série a partir de uma lista de pares (data, valor).

    Ordena por data e, se uma data aparecer repetida, fica o último valor lido.
    Para isso usa um dicionário data -> valor (as chaves não se repetem).
    """
    por_data = {}
    for data, valor in pontos:
        por_data[data] = valor
    datas = sorted(por_data)
    valores = []
    for data in datas:
        valores.append(por_data[data])
    return {"nome": nome, "codigo": codigo, "unidade": unidade, "origem": origem,
            "datas": datas, "valores": valores}


def nova_serie_como(modelo, nome, datas, valores):
    """Série nova com o código, a unidade e a origem de 'modelo' (para resultados de cálculos)."""
    return {"nome": nome, "codigo": modelo.get("codigo", ""), "unidade": modelo.get("unidade", ""),
            "origem": modelo.get("origem", ""), "datas": list(datas), "valores": list(valores)}


def numero_valores(serie):
    """Quantos valores não estão em falta."""
    n = 0
    for valor in serie["valores"]:
        if valor is not None:
            n += 1
    return n


def periodicidade(serie):
    """'anual', 'trimestral', 'mensal' ou 'outra', a partir dos meses das datas."""
    meses = set()
    for data in serie["datas"]:
        meses.add(int(data[5:7]))
    if meses <= {12} and all(d.endswith("-12-31") for d in serie["datas"]):
        return "anual"
    if meses <= {3, 6, 9, 12}:
        return "trimestral"
    return "mensal" if len(meses) > 4 else "outra"


def desfasamento_homologo(serie):
    """Número de observações num ano: 1 (anual), 4 (trimestral) ou 12 (mensal)."""
    return {"anual": 1, "trimestral": 4, "mensal": 12}.get(periodicidade(serie), 1)


def rotulo_data(data, tipo):
    """Texto curto de uma data: '2025' (anual), '2025 T3' (trimestral) ou '2025-09' (outras)."""
    if tipo == "anual":
        return data[:4]
    if tipo == "trimestral":
        return f"{data[:4]} {TRIMESTRES.get(int(data[5:7]), data[5:7])}"
    return data[:7]


def filtrar_periodo(serie, ano_inicio=None, ano_fim=None):
    """Nova série só com as observações entre ano_inicio e ano_fim (inclusive; None = sem limite)."""
    datas = []
    valores = []
    for i in range(len(serie["datas"])):
        ano = int(serie["datas"][i][:4])
        if (ano_inicio is None or ano >= ano_inicio) and (ano_fim is None or ano <= ano_fim):
            datas.append(serie["datas"][i])
            valores.append(serie["valores"][i])
    return nova_serie_como(serie, serie["nome"], datas, valores)


def valores_por_data(serie):
    """Dicionário data -> valor, só com os valores que não estão em falta."""
    mapa = {}
    for i in range(len(serie["datas"])):
        if serie["valores"][i] is not None:
            mapa[serie["datas"][i]] = serie["valores"][i]
    return mapa


def alinhar(lista_series):
    """Alinha várias séries pelas datas em que TODAS têm valor.

    Devolve (datas, colunas), em que colunas[k] é a lista dos valores da série k
    nessas datas. Algoritmo: interseção dos conjuntos de datas de cada série
    (operação & entre conjuntos) e depois leitura de cada valor num dicionário
    data -> valor, que se faz em tempo constante.
    """
    mapas = [valores_por_data(s) for s in lista_series]
    comuns = set(mapas[0])
    for mapa in mapas[1:]:
        comuns = comuns & set(mapa)
    datas = sorted(comuns)
    colunas = []
    for mapa in mapas:
        colunas.append([mapa[d] for d in datas])
    return datas, colunas


def taxa_variacao(serie, desfasamento=None):
    """Taxa de variação em %: 100 * (v[t] / v[t - d] - 1).

    d = desfasamento (por omissão a variação homóloga: 1 nas séries anuais, 4 nas
    trimestrais, 12 nas mensais). Fica None quando falta um dos valores ou quando
    o valor anterior é 0 (a divisão não está definida).
    """
    if desfasamento is None:
        desfasamento = desfasamento_homologo(serie)
    datas = serie["datas"][desfasamento:]
    taxas = []
    for i in range(desfasamento, len(serie["valores"])):
        atual = serie["valores"][i]
        anterior = serie["valores"][i - desfasamento]
        if atual is None or anterior is None or anterior == 0:
            taxas.append(None)
        else:
            taxas.append(100 * (atual / anterior - 1))
    return nova_serie_como(serie, f"Taxa de variação (%) - {serie['nome']}", datas, taxas)


def media_movel(serie, janela):
    """Média das últimas 'janela' observações (só quando nenhuma está em falta).

    Usa uma soma deslizante: em cada passo soma o valor que entra e tira o que sai
    da janela, em vez de voltar a somar 'janela' valores (O(n) em vez de O(n x janela)).
    """
    datas = []
    medias = []
    soma = 0.0
    em_falta = 0                       # quantos valores em falta há dentro da janela
    valores = serie["valores"]
    for i in range(len(valores)):
        if valores[i] is None:
            em_falta += 1
        else:
            soma += valores[i]
        if i >= janela:                # o valor da posição i - janela sai da janela
            if valores[i - janela] is None:
                em_falta -= 1
            else:
                soma -= valores[i - janela]
        if i >= janela - 1:
            datas.append(serie["datas"][i])
            medias.append(soma / janela if em_falta == 0 else None)
    return nova_serie_como(serie, f"Média móvel de {janela} períodos - {serie['nome']}",
                           datas, medias)


def estatisticas(serie):
    """Estatísticas descritivas dos valores que não estão em falta.

    Devolve um dicionário com n, primeiro/último (data e valor), mínimo/máximo (data
    e valor), média, desvio-padrão (amostral, divisor n - 1), variação total (%) e
    taxa média de crescimento anual composta (TMCA, %), esta só para valores positivos.
    """
    pares = []
    for i in range(len(serie["datas"])):
        if serie["valores"][i] is not None:
            pares.append((serie["datas"][i], serie["valores"][i]))
    n = len(pares)
    if n == 0:
        return {"n": 0}
    i_min = 0
    i_max = 0
    soma = 0.0
    for i in range(n):                         # mínimo, máximo e soma numa só passagem
        if pares[i][1] < pares[i_min][1]:
            i_min = i
        if pares[i][1] > pares[i_max][1]:
            i_max = i
        soma += pares[i][1]
    media = soma / n
    desvio = None
    if n > 1:
        quadrados = 0.0
        for _, valor in pares:
            quadrados += (valor - media) ** 2
        desvio = math.sqrt(quadrados / (n - 1))
    primeiro, ultimo = pares[0], pares[-1]
    variacao = None
    tmca = None
    if primeiro[1] != 0:
        variacao = 100 * (ultimo[1] / primeiro[1] - 1)
    anos = int(ultimo[0][:4]) - int(primeiro[0][:4])
    if anos > 0 and primeiro[1] > 0 and ultimo[1] > 0:
        tmca = 100 * ((ultimo[1] / primeiro[1]) ** (1 / anos) - 1)
    return {"n": n, "primeiro": primeiro, "ultimo": ultimo, "minimo": pares[i_min],
            "maximo": pares[i_max], "media": media, "desvio_padrao": desvio,
            "variacao_total": variacao, "tmca": tmca}

"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 4 - Economics Dashboard: análises económicas

  identificar_componentes  encontra, pelo nome, as séries do PIB e das componentes da despesa
  pib_otica_despesa        D = C + I + G + X - M, comparação com o PIB publicado, pesos no
                           PIB, contributos para o crescimento, saldo externo e abertura
  deflator_pib             deflator implícito do PIB e crescimento nominal, real e dos preços
  decompor_investimento    FBC = FBCF + variação de existências + aquisições líquidas de
                           objetos de valor (calculadas como resíduo)

Notação: C = consumo privado (famílias e instituições sem fim lucrativo), I = formação
bruta de capital (investimento), G = consumo público, X = exportações e M = importações
de bens e serviços. Todas a preços correntes.
"""

from leitura import sem_acentos
from series import alinhar, criar_serie

PAPEIS = ["C", "I", "G", "X", "M"]
NOMES_PAPEIS = {"PIB": "PIB", "C": "Consumo privado", "I": "Investimento (FBC)",
                "G": "Consumo público", "X": "Exportações", "M": "Importações",
                "PIB_VOLUME": "PIB em volume (dados encadeados)",
                "FBCF": "Formação bruta de capital fixo", "VE": "Variação de existências"}

# Para cada papel: palavras que o nome TEM de conter e palavras que NÃO pode conter
# (todas sem acentos e em minúsculas).
REGRAS = {
    "PIB": (["pib"], ["volume", "encadead", "tvh", "taxa", "per capita"]),
    "C": (["consumo privado"], ["volume", "encadead", "tvh", "taxa"]),
    "G": (["consumo publico"], ["volume", "encadead", "tvh", "taxa"]),
    "I": (["formacao bruta de capital"], ["fixo", "volume", "encadead", "tvh", "taxa"]),
    "X": (["exportacoes de bens e servicos"], ["volume", "encadead", "tvh", "taxa"]),
    "M": (["importacoes de bens e servicos"], ["volume", "encadead", "tvh", "taxa"]),
    # séries usadas noutras análises
    "PIB_VOLUME": (["pib", "volume"], ["tvh", "taxa", "per capita"]),
    "FBCF": (["formacao bruta de capital fixo"], ["volume", "encadead", "tvh", "taxa"]),
    "VE": (["variacao de existencias"], ["volume", "encadead", "tvh", "taxa"]),
}


def corresponde(nome, papel):
    """Indica se o nome de uma série corresponde ao papel (PIB, C, I, G, X ou M)."""
    texto = sem_acentos(nome)
    obrigatorias, proibidas = REGRAS[papel]
    if papel == "PIB" and "produto interno bruto" in texto:
        texto += " pib"
    return all(p in texto for p in obrigatorias) and not any(p in texto for p in proibidas)


def identificar_componentes(lista_series, papeis=None):
    """Devolve {papel: série} com a primeira série que corresponde a cada papel.

    Por omissão procura o PIB e as 5 componentes da despesa; 'papeis' permite
    procurar outras (por exemplo ["PIB", "PIB_VOLUME"] para o deflator).
    """
    if papeis is None:
        papeis = ["PIB"] + PAPEIS
    encontradas = {}
    for papel in papeis:
        for serie in lista_series:
            if corresponde(serie["nome"], papel):
                encontradas[papel] = serie
                break
    return encontradas


def pib_otica_despesa(componentes):
    """Análise do PIB na ótica da despesa para os anos em que há todas as séries.

    componentes: {"PIB": série, "C": série, "I": série, "G": série, "X": série, "M": série}
    Devolve uma lista de linhas (dicionários), uma por ano, com:
      valores    C, I, G, X, M, D = C + I + G + X - M, PIB publicado e a diferença D - PIB
      pesos      cada componente em % do PIB (M com sinal negativo)
      contributos para a taxa de crescimento do PIB, em pontos percentuais:
                 (componente_t - componente_(t-1)) / PIB_(t-1) x 100 (M com sinal negativo);
                 como D = PIB, a soma dos 5 contributos é a taxa de crescimento do PIB
      saldo      X - M (saldo externo de bens e serviços) e abertura (X + M) / PIB x 100
    """
    ordem = ["PIB"] + PAPEIS
    datas, colunas = alinhar([componentes[p] for p in ordem])
    v = {ordem[k]: colunas[k] for k in range(len(ordem))}
    sinal = {"C": 1, "I": 1, "G": 1, "X": 1, "M": -1}
    linhas = []
    for t in range(len(datas)):
        d = v["C"][t] + v["I"][t] + v["G"][t] + v["X"][t] - v["M"][t]
        pib = v["PIB"][t]
        linha = {"data": datas[t], "D": d, "PIB": pib, "diferenca": d - pib,
                 "saldo_externo": v["X"][t] - v["M"][t],
                 "abertura": (v["X"][t] + v["M"][t]) / pib * 100,
                 "crescimento_pib": None}
        for p in PAPEIS:
            linha[p] = v[p][t]
            linha["peso_" + p] = sinal[p] * v[p][t] / pib * 100
            linha["contributo_" + p] = None
        if t > 0 and int(datas[t][:4]) - int(datas[t - 1][:4]) == 1:   # anos seguidos
            pib_anterior = v["PIB"][t - 1]
            linha["crescimento_pib"] = (pib / pib_anterior - 1) * 100
            for p in PAPEIS:
                linha["contributo_" + p] = sinal[p] * (v[p][t] - v[p][t - 1]) / pib_anterior * 100
        linhas.append(linha)
    return linhas


def deflator_pib(pib_nominal, pib_volume):
    """Deflator implícito do PIB = PIB nominal / PIB em volume x 100.

    Os dados encadeados em volume estão a preços do ano de referência (2021 no
    BPstat), por isso o deflator vale 100 nesse ano. Devolve uma lista de linhas
    {data, deflator, cresc_nominal, cresc_real, cresc_precos} (taxas em %).
    A taxa de crescimento nominal é aproximadamente a real mais a dos preços:
    (1 + nominal) = (1 + real) x (1 + preços).
    """
    datas, (nominal, volume) = alinhar([pib_nominal, pib_volume])
    deflator = [nominal[t] / volume[t] * 100 for t in range(len(datas))]
    linhas = []
    for t in range(len(datas)):
        linha = {"data": datas[t], "nominal": nominal[t], "volume": volume[t],
                 "deflator": deflator[t], "cresc_nominal": None, "cresc_real": None,
                 "cresc_precos": None}
        if t > 0 and int(datas[t][:4]) - int(datas[t - 1][:4]) == 1:
            linha["cresc_nominal"] = (nominal[t] / nominal[t - 1] - 1) * 100
            linha["cresc_real"] = (volume[t] / volume[t - 1] - 1) * 100
            linha["cresc_precos"] = (deflator[t] / deflator[t - 1] - 1) * 100
        linhas.append(linha)
    return linhas


def decompor_investimento(fbc, fbcf, existencias):
    """FBC = FBCF + variação de existências + objetos de valor (resíduo calculado).

    Devolve linhas {data, FBC, FBCF, existencias, objetos_valor, peso_fbcf}.
    """
    datas, (v_fbc, v_fbcf, v_ve) = alinhar([fbc, fbcf, existencias])
    linhas = []
    for t in range(len(datas)):
        linhas.append({"data": datas[t], "FBC": v_fbc[t], "FBCF": v_fbcf[t],
                       "existencias": v_ve[t],
                       "objetos_valor": v_fbc[t] - v_fbcf[t] - v_ve[t],
                       "peso_fbcf": v_fbcf[t] / v_fbc[t] * 100})
    return linhas


def serie_de_linhas(linhas, campo, nome, modelo):
    """Converte uma coluna de uma tabela de resultados numa série (para gráficos e CSV)."""
    pontos = [(l["data"], l[campo]) for l in linhas]
    return criar_serie(nome, pontos, "", modelo.get("unidade", ""), modelo.get("origem", ""))

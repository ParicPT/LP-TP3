"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 4 - Painel de Visualização de Dados Económicos do Banco de Portugal
              (Economics Dashboard) - programa principal

O utilizador:
  - escolhe os ficheiros CSV a analisar (na pasta dados/ ou noutro sítio do computador)
    ou, opcionalmente, indica um endereço URL (ficheiro CSV ou API do BPstat);
  - escolhe o tipo de análise (valores, taxa de variação, média móvel, comparação de
    séries, PIB na ótica da despesa, deflator do PIB) e o tipo de gráfico;
  - obtém ficheiros PNG com os gráficos e ficheiros CSV com os dados filtrados, na
    pasta resultados/, e (opcional) uma página HTML com tudo, resultados/index.html.

Módulos: leitura (CSV, JSON-stat, URL), series (estrutura de dados e operações),
analises (economia), graficos (matplotlib) e pagina_html.
"""

import csv
import os

import analises
import graficos
import leitura
import pagina_html
import series as S

PASTA = os.path.dirname(os.path.abspath(__file__))
PASTA_DADOS = os.path.join(PASTA, "dados")
PASTA_RESULTADOS = os.path.join(PASTA, "resultados")
MAX_SERIES_GRAFICO = 6                    # mais do que 6 cores deixam de se distinguir


# ---------------------------------------------------------------------------
# Leitura de dados com validação
# ---------------------------------------------------------------------------

def ler_inteiro_no_intervalo(mensagem, minimo, maximo):
    """Pede um número inteiro ao utilizador até este estar no intervalo [minimo, maximo]."""
    while True:
        texto = input(mensagem)
        try:
            valor = int(texto)
        except ValueError:
            print(f"  Erro: '{texto}' não é um número inteiro. Tente novamente.")
            continue
        if minimo <= valor <= maximo:
            return valor
        print(f"  Erro: o valor tem de estar entre {minimo} e {maximo}. Tente novamente.")


def ler_ano_opcional(mensagem):
    """Pede um ano (4 algarismos); Enter devolve None (sem limite)."""
    while True:
        texto = input(mensagem).strip()
        if texto == "":
            return None
        if texto.isdigit() and 1800 <= int(texto) <= 2200:
            return int(texto)
        print("  Erro: escreva um ano com 4 algarismos (ex.: 2010) ou carregue em Enter.")


def interpretar_lista(texto, maximo):
    """'1,3,5' ou '2-4' ou '1, 4-6' -> lista de inteiros entre 1 e maximo (sem repetições).

    Lança ValueError se algum elemento não for válido.
    """
    numeros = []
    for parte in texto.replace(" ", "").split(","):
        if "-" in parte:
            a, b = parte.split("-", 1)
            intervalo = list(range(int(a), int(b) + 1))
        else:
            intervalo = [int(parte)]
        for n in intervalo:
            if not 1 <= n <= maximo:
                raise ValueError(n)
            if n not in numeros:
                numeros.append(n)
    if not numeros:
        raise ValueError("lista vazia")
    return numeros


def ler_lista(mensagem, maximo, minimo_elementos=1, maximo_elementos=None):
    while True:
        texto = input(mensagem)
        try:
            numeros = interpretar_lista(texto, maximo)
        except ValueError:
            print(f"  Erro: escreva números de 1 a {maximo} separados por vírgulas (ex.: 1,3,5 ou 2-4).")
            continue
        if len(numeros) < minimo_elementos:
            print(f"  Erro: escolha pelo menos {minimo_elementos}.")
        elif maximo_elementos is not None and len(numeros) > maximo_elementos:
            print(f"  Erro: escolha no máximo {maximo_elementos}.")
        else:
            return numeros


# ---------------------------------------------------------------------------
# Formatação e ficheiros
# ---------------------------------------------------------------------------

def numero(valor, casas=1):
    """Número para a consola com espaço nos milhares: 308538.234 -> '308 538.2'."""
    if valor is None:
        return "-"
    if round(valor, casas) == 0:
        valor = 0.0                       # evita '-0.000' quando o valor é -0.0000001
    return f"{valor:,.{casas}f}".replace(",", " ")


def numero_csv(valor, casas=3):
    """Número para CSV com vírgula decimal (o que o Excel português espera): '308538,234'."""
    if valor is None:
        return ""
    return f"{valor:.{casas}f}".replace(".", ",")


def nome_ficheiro(texto):
    """Texto -> nome de ficheiro simples: 'PIB a preços...' -> 'pib_a_precos'."""
    limpo = leitura.sem_acentos(texto)
    partes = []
    palavra = ""
    for c in limpo:
        if c.isalnum():
            palavra += c
        elif palavra:
            partes.append(palavra)
            palavra = ""
    if palavra:
        partes.append(palavra)
    return "_".join(partes[:6]) or "serie"


def caminho_resultado(nome):
    os.makedirs(PASTA_RESULTADOS, exist_ok=True)
    return os.path.join(PASTA_RESULTADOS, nome)


def relativo(caminho):
    """Caminho a partir da pasta do programa (ex.: 'resultados/ex4_pib.png'), para as mensagens."""
    return os.path.relpath(caminho, PASTA).replace("\\", "/")


def gravar_csv(nome, cabecalho, linhas):
    """Grava uma tabela em resultados/nome (separador ';', vírgula decimal)."""
    caminho = caminho_resultado(nome)
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.writer(f, delimiter=";")
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)
    return caminho


def intervalo_datas(datas):
    """'1995-2025' (ou '2024 T1-2026 T3') a partir das datas de uma série ou tabela."""
    tipo = "anual" if all(d.endswith("-12-31") for d in datas) else "trimestral"
    return f"{S.rotulo_data(datas[0], tipo)}-{S.rotulo_data(datas[-1], tipo)}"


def texto_periodo(ano_inicio, ano_fim):
    if ano_inicio is None and ano_fim is None:
        return "todo o período"
    return f"{ano_inicio or 'início'}-{ano_fim or 'fim'}"


# ---------------------------------------------------------------------------
# Estado do programa: séries carregadas, origens e secções da página HTML
# ---------------------------------------------------------------------------

def novo_estado():
    return {"series": [], "origens": [], "seccoes": []}


def adicionar_series(estado, novas, origem):
    """Junta as séries lidas às já carregadas; uma série com o mesmo código (ou, sem código,
    o mesmo nome) substitui a anterior em vez de aparecer duas vezes."""
    for nova in novas:
        posicao = None
        for i in range(len(estado["series"])):
            antiga = estado["series"][i]
            if (nova["codigo"] and nova["codigo"] == antiga["codigo"]) or \
                    (not nova["codigo"] and nova["nome"] == antiga["nome"]):
                posicao = i
        if posicao is None:
            estado["series"].append(nova)
        else:
            estado["series"][posicao] = nova
    if origem not in estado["origens"]:
        estado["origens"].append(origem)


def descrever(serie):
    """Período, periodicidade e número de valores de uma série, numa linha."""
    if not serie["datas"]:
        return "sem dados"
    tipo = S.periodicidade(serie)
    return (f"{S.rotulo_data(serie['datas'][0], tipo)} a {S.rotulo_data(serie['datas'][-1], tipo)}, "
            f"{tipo}, {S.numero_valores(serie)} valores")


def mostrar_lidas(novas):
    print(f"Foram lidas {len(novas)} série(s):")
    for s in novas:
        codigo = f" [{s['codigo']}]" if s["codigo"] else ""
        print(f"  - {s['nome']}{codigo}: {descrever(s)}")


# ---------------------------------------------------------------------------
# Opções 1 a 3: carregar e listar séries
# ---------------------------------------------------------------------------

def opcao_carregar_ficheiro(estado):
    """Opção 1: escolher um ficheiro da pasta dados/ (ou escrever o caminho de outro)."""
    ficheiros = []
    if os.path.isdir(PASTA_DADOS):
        ficheiros = sorted(f for f in os.listdir(PASTA_DADOS)
                           if f.lower().endswith((".csv", ".json")))
    print("Ficheiros na pasta dados/:")
    for i in range(len(ficheiros)):
        print(f"  {i + 1:>2} - {ficheiros[i]}")
    print("   0 - Outro ficheiro (escrever o caminho)")
    escolha = ler_inteiro_no_intervalo(f"Ficheiro (0 a {len(ficheiros)}): ", 0, len(ficheiros))
    if escolha == 0:
        caminho = input("Caminho do ficheiro: ").strip().strip('"')
    else:
        caminho = os.path.join(PASTA_DADOS, ficheiros[escolha - 1])
    try:
        novas = leitura.carregar(caminho)
    except leitura.ErroLeitura as erro:
        print(f"Erro: {erro}")
        return
    adicionar_series(estado, novas, leitura.nome_curto(caminho))
    mostrar_lidas(novas)


def opcao_carregar_url(estado):
    """Opção 2 (opcional): ler de um endereço URL ou pelos números das séries do BPstat."""
    print("Escreva o endereço (http:// ou https://) de um ficheiro CSV ou de um dataset da API do")
    print("BPstat, ou os números das séries do BPstat separados por vírgulas (ex.: 12518356,12518358).")
    texto = input("Endereço ou números: ").strip()
    try:
        if leitura.e_url(texto):
            enderecos = [texto]
        else:
            codigos = [int(c) for c in texto.replace(" ", "").split(",") if c]
            if not codigos:
                print("Nada a ler.")
                return
            enderecos = leitura.url_series_bpstat(codigos)
            if not enderecos:
                print("O BPstat não devolveu nenhuma das séries pedidas.")
                return
        for endereco in enderecos:
            novas = leitura.carregar(endereco)
            adicionar_series(estado, novas, endereco)
            mostrar_lidas(novas)
    except ValueError:
        print("Erro: escreva um endereço começado por http(s):// ou números separados por vírgulas.")
    except (leitura.ErroLeitura, KeyError) as erro:
        print(f"Erro: {erro}")


def opcao_listar(estado):
    """Opção 3: lista das séries carregadas."""
    if not estado["series"]:
        print("Ainda não há séries carregadas (opções 1 ou 2).")
        return
    print(f"{len(estado['series'])} série(s) carregada(s):")
    for i in range(len(estado["series"])):
        s = estado["series"][i]
        print(f"  {i + 1:>2} - {s['nome']}")
        print(f"       código {s['codigo'] or '-'}, {s['unidade'] or 'unidade não indicada'}, "
              f"{descrever(s)} (de {s['origem']})")


def escolher_serie(estado, mensagem="Série"):
    opcao_listar(estado)
    n = ler_inteiro_no_intervalo(f"{mensagem} (1 a {len(estado['series'])}): ", 1,
                                 len(estado["series"]))
    return estado["series"][n - 1]


def ler_periodo():
    inicio = ler_ano_opcional("Ano inicial (Enter = desde o início): ")
    fim = ler_ano_opcional("Ano final (Enter = até ao fim): ")
    if inicio is not None and fim is not None and inicio > fim:
        print("  O ano inicial é posterior ao final: os dois foram trocados.")
        inicio, fim = fim, inicio
    return inicio, fim


def escolher_tipo_grafico():
    escolha = ler_inteiro_no_intervalo("Gráfico (1 = linhas, 2 = barras): ", 1, 2)
    return "linhas" if escolha == 1 else "barras"


# ---------------------------------------------------------------------------
# Opção 4: análise de uma série
# ---------------------------------------------------------------------------

def mostrar_estatisticas(serie, niveis=True):
    """Mostra as estatísticas; a variação total e a TMCA só fazem sentido para níveis
    (valores), não para uma série de taxas de variação (niveis=False)."""
    est = S.estatisticas(serie)
    if est["n"] == 0:
        print("  A série não tem valores neste período.")
        return []
    tipo = S.periodicidade(serie)
    linhas = [
        ["Observações", str(est["n"])],
        ["Primeiro valor", f"{numero(est['primeiro'][1], 2)} ({S.rotulo_data(est['primeiro'][0], tipo)})"],
        ["Último valor", f"{numero(est['ultimo'][1], 2)} ({S.rotulo_data(est['ultimo'][0], tipo)})"],
        ["Mínimo", f"{numero(est['minimo'][1], 2)} ({S.rotulo_data(est['minimo'][0], tipo)})"],
        ["Máximo", f"{numero(est['maximo'][1], 2)} ({S.rotulo_data(est['maximo'][0], tipo)})"],
        ["Média", numero(est["media"], 2)],
        ["Desvio-padrão", numero(est["desvio_padrao"], 2)],
    ]
    if niveis and est["variacao_total"] is not None:
        linhas.append(["Variação total", f"{numero(est['variacao_total'], 1)} %"])
    if niveis and est["tmca"] is not None:
        linhas.append(["Crescimento médio anual (TMCA)", f"{numero(est['tmca'], 2)} %"])
    for nome, valor in linhas:
        print(f"  {nome:<32}{valor}")
    return linhas


def opcao_analisar_serie(estado):
    """Opção 4: valores, taxa de variação ou média móvel de uma série, com gráfico e CSV."""
    if not estado["series"]:
        print("Carregue primeiro um ficheiro (opção 1).")
        return
    serie = escolher_serie(estado)
    print("Análise: 1 = valores ; 2 = taxa de variação homóloga (%) ; 3 = média móvel")
    analise = ler_inteiro_no_intervalo("Análise (1 a 3): ", 1, 3)
    inicio, fim = ler_periodo()
    tipo_grafico = escolher_tipo_grafico()
    resultado = serie
    rotulo_y = serie["unidade"] or "Valor"
    if analise == 2:
        resultado = S.taxa_variacao(serie)
        rotulo_y = "Taxa de variação (%)"
    elif analise == 3:
        janela = ler_inteiro_no_intervalo("Número de períodos da média (2 a 12): ", 2, 12)
        resultado = S.media_movel(serie, janela)
    resultado = S.filtrar_periodo(resultado, inicio, fim)
    if S.numero_valores(resultado) == 0:
        print("Não há valores nesse período.")
        return
    print(f"\n{resultado['nome']} ({texto_periodo(inicio, fim)})")
    linhas_estatisticas = mostrar_estatisticas(resultado, niveis=analise != 2)
    tipo = S.periodicidade(resultado)
    ultimos = list(range(max(0, len(resultado["datas"]) - 8), len(resultado["datas"])))
    print("  Últimos valores: " + "  ".join(
        f"{S.rotulo_data(resultado['datas'][i], tipo)}: {numero(resultado['valores'][i], 1)}"
        for i in ultimos))
    base = f"ex4_{['valores', 'variacao', 'media_movel'][analise - 1]}_{nome_ficheiro(serie['nome'])}"
    titulos = {1: serie["nome"], 2: f"Taxa de variação homóloga: {serie['nome']}",
               3: resultado["nome"]}
    png = graficos.grafico_series([resultado], titulos[analise][:90], rotulo_y,
                                  caminho_resultado(base + ".png"), tipo_grafico,
                                  subtitulo=f"Fonte: BPstat ({serie['origem']}), "
                                            f"{intervalo_datas(resultado['datas'])}")
    csv_caminho = gravar_csv(base + ".csv", ["data", resultado["nome"]],
                             [[resultado["datas"][i], numero_csv(resultado["valores"][i])]
                              for i in range(len(resultado["datas"]))])
    print(f"Gráfico: {relativo(png)}\nCSV: {relativo(csv_caminho)}")
    estado["seccoes"].append(pagina_html.nova_seccao(
        titulos[analise], [f"Período: {texto_periodo(inicio, fim)}. Unidade: {rotulo_y}."],
        [png], (["Estatística", "Valor"], linhas_estatisticas)))


# ---------------------------------------------------------------------------
# Opção 5: comparar séries
# ---------------------------------------------------------------------------

def opcao_comparar(estado):
    """Opção 5: várias séries no mesmo gráfico, em valores ou em índice (1.º período = 100)."""
    if len(estado["series"]) < 2:
        print("São precisas pelo menos 2 séries carregadas.")
        return
    opcao_listar(estado)
    numeros = ler_lista(f"Séries a comparar (ex.: 1,3,5; no máximo {MAX_SERIES_GRAFICO}): ",
                        len(estado["series"]), 2, MAX_SERIES_GRAFICO)
    escolhidas = [estado["series"][n - 1] for n in numeros]
    print("Escala: 1 = valores ; 2 = índice (primeiro período comum = 100)")
    escala = ler_inteiro_no_intervalo("Escala (1 ou 2): ", 1, 2)
    inicio, fim = ler_periodo()
    tipo_grafico = escolher_tipo_grafico()
    filtradas = [S.filtrar_periodo(s, inicio, fim) for s in escolhidas]
    datas, colunas = S.alinhar(filtradas)
    if not datas:
        print("As séries escolhidas não têm datas em comum nesse período.")
        return
    if escala == 2:
        colunas = [[100 * v / coluna[0] for v in coluna] for coluna in colunas]
    finais = [S.nova_serie_como(filtradas[k], filtradas[k]["nome"], datas, colunas[k])
              for k in range(len(filtradas))]
    tipo = S.periodicidade(finais[0])
    titulo = "Comparação de séries" + (" (índice, 1.º período = 100)" if escala == 2 else "")
    rotulo_y = f"Índice ({S.rotulo_data(datas[0], tipo)} = 100)" if escala == 2 else \
        (finais[0]["unidade"] or "Valor")
    base = "ex4_comparacao_" + "_".join(s["codigo"] or str(k) for k, s in enumerate(finais))
    png = graficos.grafico_series(finais, titulo, rotulo_y, caminho_resultado(base + ".png"),
                                  tipo_grafico, subtitulo=f"Fonte: BPstat, {intervalo_datas(datas)}")
    cabecalho = ["data"] + [s["nome"] for s in finais]
    linhas = [[datas[i]] + [numero_csv(colunas[k][i]) for k in range(len(finais))]
              for i in range(len(datas))]
    csv_caminho = gravar_csv(base + ".csv", cabecalho, linhas)
    print(f"\n  {'Série':<62}{S.rotulo_data(datas[0], tipo):>12}{S.rotulo_data(datas[-1], tipo):>12}")
    for k in range(len(finais)):
        print(f"  {finais[k]['nome'][:60]:<62}{numero(colunas[k][0]):>12}{numero(colunas[k][-1]):>12}")
    print(f"Gráfico: {relativo(png)}\nCSV: {relativo(csv_caminho)}")
    estado["seccoes"].append(pagina_html.nova_seccao(
        titulo, [f"Séries: {'; '.join(s['nome'] for s in finais)}. "
                 f"Período: {texto_periodo(inicio, fim)}."], [png]))


# ---------------------------------------------------------------------------
# Opção 6: PIB na ótica da despesa
# ---------------------------------------------------------------------------

def completar_componentes(estado, papeis):
    """Identifica as séries de cada papel pelo nome; as que faltarem são escolhidas à mão."""
    encontradas = analises.identificar_componentes(estado["series"], papeis)
    for papel in papeis:
        if papel in encontradas:
            print(f"  {analises.NOMES_PAPEIS[papel]:<34}-> {encontradas[papel]['nome']}")
        else:
            print(f"  Não encontrei a série de '{analises.NOMES_PAPEIS[papel]}'.")
            encontradas[papel] = escolher_serie(estado, f"Série para {analises.NOMES_PAPEIS[papel]}")
    return encontradas


def detalhe_investimento(estado, fbc, inicio, fim):
    """Se a FBCF e a variação de existências estiverem carregadas, mostra que
    FBC = FBCF + variação de existências + objetos de valor. Devolve frases para a página."""
    extra = analises.identificar_componentes(estado["series"], ["FBCF", "VE"])
    if len(extra) < 2:
        return []
    linhas = analises.decompor_investimento(S.filtrar_periodo(fbc, inicio, fim),
                                            S.filtrar_periodo(extra["FBCF"], inicio, fim),
                                            S.filtrar_periodo(extra["VE"], inicio, fim))
    if not linhas:
        return []
    print("\n  Investimento: FBC = FBCF + variação de existências + objetos de valor (resíduo)")
    print(f"  {'Ano':<6}{'FBC':>10}{'FBCF':>10}{'Existências':>13}{'Obj. valor':>12}{'FBCF/FBC %':>12}")
    for l in (linhas[0], linhas[-1]):
        print(f"  {l['data'][:4]:<6}{numero(l['FBC']):>10}{numero(l['FBCF']):>10}"
              f"{numero(l['existencias']):>13}{numero(l['objetos_valor']):>12}"
              f"{numero(l['peso_fbcf']):>12}")
    ultima = linhas[-1]
    return [f"Investimento em {ultima['data'][:4]}: a formação bruta de capital fixo é "
            f"{numero(ultima['peso_fbcf'])} % da FBC; a variação de existências vale "
            f"{numero(ultima['existencias'])} e as aquisições líquidas de objetos de valor "
            f"{numero(ultima['objetos_valor'])} milhões de euros."]


def opcao_pib(estado):
    """Opção 6: D = C + I + G + X - M, pesos no PIB e contributos para o crescimento."""
    if not estado["series"]:
        print("Carregue primeiro as séries do PIB e das componentes da despesa (opção 1).")
        return
    print("Séries usadas (identificadas pelo nome):")
    comp = completar_componentes(estado, ["PIB"] + analises.PAPEIS)
    inicio, fim = ler_periodo()
    filtradas = {p: S.filtrar_periodo(comp[p], inicio, fim) for p in comp}
    linhas = analises.pib_otica_despesa(filtradas)
    if not linhas:
        print("As séries não têm anos em comum nesse período.")
        return
    print(f"\nPIB na ótica da despesa, milhões de euros a preços correntes "
          f"({texto_periodo(inicio, fim)})")
    print(f"  {'Ano':<6}{'C':>11}{'I':>10}{'G':>10}{'X':>11}{'M':>11}{'D=C+I+G+X-M':>14}"
          f"{'PIB':>11}{'D-PIB':>8}{'Cresc.%':>9}")
    for l in linhas:
        print(f"  {l['data'][:4]:<6}{numero(l['C']):>11}{numero(l['I']):>10}{numero(l['G']):>10}"
              f"{numero(l['X']):>11}{numero(l['M']):>11}{numero(l['D']):>14}{numero(l['PIB']):>11}"
              f"{numero(l['diferenca'], 3):>8}{numero(l['crescimento_pib'], 2):>9}")
    maior = max(abs(l["diferenca"]) for l in linhas)
    print(f"  Maior diferença |D - PIB| no período: {maior:.3f} milhões de euros")
    primeira, ultima = linhas[0], linhas[-1]
    print(f"\n  Peso no PIB (%)          {primeira['data'][:4]:>8}{ultima['data'][:4]:>8}")
    for p in analises.PAPEIS:
        print(f"  {analises.NOMES_PAPEIS[p]:<25}{numero(primeira['peso_' + p]):>8}"
              f"{numero(ultima['peso_' + p]):>8}")
    print(f"  {'Saldo externo (X-M)':<25}{numero(primeira['saldo_externo'] / primeira['PIB'] * 100):>8}"
          f"{numero(ultima['saldo_externo'] / ultima['PIB'] * 100):>8}")
    print(f"  {'Abertura (X+M)/PIB':<25}{numero(primeira['abertura']):>8}{numero(ultima['abertura']):>8}")
    detalhe = detalhe_investimento(estado, comp["I"], inicio, fim)

    datas = [l["data"] for l in linhas]
    cores = [graficos.CORES_COMPONENTES[p] for p in analises.PAPEIS]
    sufixo = f"{datas[0][:4]}_{datas[-1][:4]}"
    sub = f"Fonte: BPstat (Banco de Portugal), milhões de euros a preços correntes, {datas[0][:4]}-{datas[-1][:4]}"
    png1 = graficos.grafico_empilhado(
        datas, [(f"{analises.NOMES_PAPEIS[p]} ({'-M' if p == 'M' else p})",
                 [(-1 if p == "M" else 1) * l[p] for l in linhas]) for p in analises.PAPEIS],
        cores, "PIB = C + I + G + X - M: as importações entram com sinal negativo",
        "Milhões de euros", caminho_resultado(f"ex4_pib_composicao_{sufixo}.png"),
        linha=("PIB publicado", [l["PIB"] for l in linhas]), subtitulo=sub)
    # nos pesos as importações aparecem em valor positivo (% do PIB), para comparar com as exportações
    pesos = [S.criar_serie(analises.NOMES_PAPEIS[p], [(l["data"], abs(l["peso_" + p])) for l in linhas])
             for p in analises.PAPEIS]
    png2 = graficos.grafico_series(pesos, "Peso de cada componente no PIB", "% do PIB",
                                   caminho_resultado(f"ex4_pib_pesos_{sufixo}.png"),
                                   subtitulo=sub.replace("milhões de euros a preços correntes",
                                                         "% do PIB"))
    com_crescimento = [l for l in linhas if l["crescimento_pib"] is not None]
    png3 = None
    if com_crescimento:
        png3 = graficos.grafico_empilhado(
            [l["data"] for l in com_crescimento],
            [(analises.NOMES_PAPEIS[p], [l["contributo_" + p] for l in com_crescimento])
             for p in analises.PAPEIS], cores,
            "Contributos para o crescimento nominal do PIB",
            "Pontos percentuais", caminho_resultado(f"ex4_pib_contributos_{sufixo}.png"),
            linha=("Crescimento do PIB (%)", [l["crescimento_pib"] for l in com_crescimento]),
            subtitulo="Contributo = variação da componente / PIB do ano anterior x 100 "
                      "(importações com sinal -)")
    cabecalho = (["ano", "C", "I", "G", "X", "M", "D", "PIB", "D_menos_PIB", "crescimento_PIB_%"]
                 + [f"peso_{p}_%" for p in analises.PAPEIS]
                 + [f"contributo_{p}_pp" for p in analises.PAPEIS]
                 + ["saldo_externo", "abertura_%"])
    tabela = []
    for l in linhas:
        tabela.append([l["data"][:4]] + [numero_csv(l[c]) for c in ("C", "I", "G", "X", "M", "D", "PIB")]
                      + [numero_csv(l["diferenca"]), numero_csv(l["crescimento_pib"], 2)]
                      + [numero_csv(l["peso_" + p], 2) for p in analises.PAPEIS]
                      + [numero_csv(l["contributo_" + p], 2) for p in analises.PAPEIS]
                      + [numero_csv(l["saldo_externo"]), numero_csv(l["abertura"], 2)])
    csv_caminho = gravar_csv(f"ex4_pib_otica_despesa_{sufixo}.csv", cabecalho, tabela)
    print(f"\nGráficos: {relativo(png1)}\n          {relativo(png2)}"
          + (f"\n          {relativo(png3)}" if png3 else ""))
    print(f"CSV: {relativo(csv_caminho)}")
    imagens = [png1, png2] + ([png3] if png3 else [])
    estado["seccoes"].append(pagina_html.nova_seccao(
        f"PIB na ótica da despesa ({datas[0][:4]}-{datas[-1][:4]})",
        ["D = C + I + G + X - M, com C = consumo privado, I = formação bruta de capital, "
         "G = consumo público, X = exportações e M = importações de bens e serviços, "
         "a preços correntes.",
         f"A maior diferença entre D e o PIB publicado foi de {maior:.3f} milhões de euros.",
         f"Em {ultima['data'][:4]}: consumo privado {numero(ultima['peso_C'])} % do PIB, "
         f"investimento {numero(ultima['peso_I'])} %, consumo público {numero(ultima['peso_G'])} %, "
         f"exportações {numero(ultima['peso_X'])} % e importações {numero(-ultima['peso_M'])} %."]
        + detalhe,
        imagens,
        (["Ano", "C", "I", "G", "X", "M", "D", "PIB", "Cresc. %"],
         [[l["data"][:4]] + [numero(l[c]) for c in ("C", "I", "G", "X", "M", "D", "PIB")]
          + [numero(l["crescimento_pib"], 2)] for l in linhas])))


# ---------------------------------------------------------------------------
# Opção 7: deflator do PIB
# ---------------------------------------------------------------------------

def opcao_deflator(estado):
    """Opção 7: crescimento nominal, real (volume) e dos preços (deflator implícito)."""
    if not estado["series"]:
        print("Carregue primeiro o PIB nominal e o PIB em volume (opção 1).")
        return
    print("Séries usadas (identificadas pelo nome):")
    comp = completar_componentes(estado, ["PIB", "PIB_VOLUME"])
    inicio, fim = ler_periodo()
    tipo_grafico = escolher_tipo_grafico()
    linhas = analises.deflator_pib(S.filtrar_periodo(comp["PIB"], inicio, fim),
                                   S.filtrar_periodo(comp["PIB_VOLUME"], inicio, fim))
    if len(linhas) < 2:
        print("São precisos pelo menos 2 anos em comum.")
        return
    print(f"\n  {'Ano':<6}{'PIB nominal':>13}{'PIB volume':>13}{'Deflator':>10}"
          f"{'Nominal %':>11}{'Real %':>8}{'Preços %':>10}")
    for l in linhas:
        print(f"  {l['data'][:4]:<6}{numero(l['nominal']):>13}{numero(l['volume']):>13}"
              f"{numero(l['deflator'], 2):>10}{numero(l['cresc_nominal'], 2):>11}"
              f"{numero(l['cresc_real'], 2):>8}{numero(l['cresc_precos'], 2):>10}")
    com = [l for l in linhas if l["cresc_nominal"] is not None]
    nomes = [("cresc_nominal", "Crescimento nominal"), ("cresc_real", "Crescimento real (volume)"),
             ("cresc_precos", "Variação do deflator (preços)")]
    tres = [S.criar_serie(nome, [(l["data"], l[campo]) for l in com]) for campo, nome in nomes]
    sufixo = f"{linhas[0]['data'][:4]}_{linhas[-1]['data'][:4]}"
    png = graficos.grafico_series(tres, "PIB: crescimento nominal = real + preços (aproximadamente)",
                                  "Taxa de variação anual (%)",
                                  caminho_resultado(f"ex4_deflator_{sufixo}.png"), tipo_grafico,
                                  subtitulo=f"Fonte: BPstat, {intervalo_datas([l['data'] for l in com])}; "
                                            f"deflator = PIB nominal / PIB em volume x 100")
    csv_caminho = gravar_csv(f"ex4_deflator_{sufixo}.csv",
                             ["ano", "PIB_nominal", "PIB_volume", "deflator", "cresc_nominal_%",
                              "cresc_real_%", "cresc_precos_%"],
                             [[l["data"][:4], numero_csv(l["nominal"]), numero_csv(l["volume"]),
                               numero_csv(l["deflator"], 4), numero_csv(l["cresc_nominal"], 2),
                               numero_csv(l["cresc_real"], 2), numero_csv(l["cresc_precos"], 2)]
                              for l in linhas])
    print(f"Gráfico: {relativo(png)}\nCSV: {relativo(csv_caminho)}")
    estado["seccoes"].append(pagina_html.nova_seccao(
        "Deflator do PIB: crescimento nominal, real e dos preços",
        ["Deflator implícito = PIB a preços correntes / PIB em volume (dados encadeados) x 100; "
         "vale 100 no ano de referência dos dados encadeados."], [png],
        (["Ano", "Deflator", "Nominal %", "Real %", "Preços %"],
         [[l["data"][:4], numero(l["deflator"], 2), numero(l["cresc_nominal"], 2),
           numero(l["cresc_real"], 2), numero(l["cresc_precos"], 2)] for l in linhas])))


# ---------------------------------------------------------------------------
# Opções 8 e 9: exportar CSV e página HTML
# ---------------------------------------------------------------------------

def opcao_exportar(estado):
    """Opção 8: grava as séries escolhidas, no período escolhido, num CSV (uma coluna por série)."""
    if not estado["series"]:
        print("Ainda não há séries carregadas.")
        return
    opcao_listar(estado)
    numeros = ler_lista("Séries a exportar (ex.: 1,3 ou 1-6): ", len(estado["series"]))
    inicio, fim = ler_periodo()
    escolhidas = [S.filtrar_periodo(estado["series"][n - 1], inicio, fim) for n in numeros]
    todas = set()
    for s in escolhidas:
        todas |= set(s["datas"])
    datas = sorted(todas)
    mapas = [S.valores_por_data(s) for s in escolhidas]
    nome = input("Nome do ficheiro (Enter = series_filtradas.csv): ").strip() or "series_filtradas.csv"
    if not nome.lower().endswith(".csv"):
        nome += ".csv"
    caminho = gravar_csv(nome, ["data"] + [s["nome"] for s in escolhidas],
                         [[d] + [numero_csv(m.get(d)) for m in mapas] for d in datas])
    print(f"{len(datas)} datas x {len(escolhidas)} séries gravadas em {relativo(caminho)}")


def opcao_html(estado):
    """Opção 9 (opcional): página HTML com todas as análises feitas nesta sessão."""
    if not estado["seccoes"]:
        print("Ainda não há análises para mostrar (opções 4 a 7).")
        return
    os.makedirs(PASTA_RESULTADOS, exist_ok=True)
    caminho = pagina_html.gerar_pagina(estado["seccoes"], estado["origens"], PASTA_RESULTADOS)
    print(f"Página gerada com {len(estado['seccoes'])} secção(ões): {relativo(caminho)}")
    print("Abra-a num browser (por exemplo, com duplo clique no ficheiro).")


def mostrar_menu(estado):
    print()
    print(f"================ MENU ({len(estado['series'])} série(s) carregada(s)) ================")
    print("1 - Carregar um ficheiro CSV do computador")
    print("2 - Carregar de um endereço URL (CSV ou API do BPstat)")
    print("3 - Listar as séries carregadas")
    print("4 - Analisar uma série (valores, variação, média móvel)")
    print("5 - Comparar séries num gráfico")
    print("6 - PIB na ótica da despesa: D = C + I + G + X - M")
    print("7 - Deflator do PIB: crescimento nominal, real e dos preços")
    print("8 - Exportar séries para CSV (com filtro de período)")
    print("9 - Gerar a página HTML com os resultados")
    print("0 - Sair")


def main():
    """Programa principal: repete o menu até o utilizador escolher 0."""
    print("=== Economics Dashboard: dados económicos do Banco de Portugal (BPstat) ===")
    estado = novo_estado()
    acoes = {1: opcao_carregar_ficheiro, 2: opcao_carregar_url, 3: opcao_listar,
             4: opcao_analisar_serie, 5: opcao_comparar, 6: opcao_pib, 7: opcao_deflator,
             8: opcao_exportar, 9: opcao_html}     # dicionário: número da opção -> função
    opcao = -1
    while opcao != 0:
        mostrar_menu(estado)
        opcao = ler_inteiro_no_intervalo("Opção: ", 0, 9)
        if opcao != 0:
            acoes[opcao](estado)
    print("Fim do programa.")


if __name__ == "__main__":
    main()

"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 4 - Economics Dashboard: leitura dos dados (ficheiros locais e endereços URL)

Formatos aceites:
  CSV  - separador ';', ',' ou tabulação (detetado automaticamente);
       - linhas de informação no topo (fonte, unidade, ...) são saltadas;
       - números com vírgula ou ponto decimal e separador de milhares (1 234,5 ou 1.234,5);
       - datas: 2025 | 2025-12-31 | 31-12-2025 | 31/12/2025 | 2025-09 | 2025T3 | 3T 2025 |
                2025 Q3 | set 2025 ...;
       - três arrumações da tabela:
           . "larga": uma coluna de datas e uma coluna por série (a mais comum);
           . "transposta": uma linha por série e uma coluna por data;
           . "longa": colunas data, série e valor (uma linha por observação).
  JSON-stat 2.0 - o formato da API do BPstat (https://bpstat.bportugal.pt/data/v1/...).

O texto é lido de um ficheiro do computador ou de um endereço http(s) (opcional (iii)).
"""

import calendar
import csv
import json
import urllib.error
import urllib.parse
import urllib.request
import unicodedata

from series import criar_serie

API_BPSTAT = "https://bpstat.bportugal.pt/data/v1"
TEMPO_LIMITE = 30                          # segundos de espera por um servidor
VALORES_EM_FALTA = {"", "-", "--", "..", "...", "x", "n.d.", "nd", "n/d", "na", "n/a", "nan",
                    "null", "none"}
MESES = {"jan": 1, "fev": 2, "feb": 2, "mar": 3, "abr": 4, "apr": 4, "mai": 5, "may": 5,
         "jun": 6, "jul": 7, "ago": 8, "aug": 8, "set": 9, "sep": 9, "out": 10, "oct": 10,
         "nov": 11, "dez": 12, "dec": 12}


class ErroLeitura(Exception):
    """O ficheiro ou o endereço não tem dados que o programa consiga interpretar."""


# ---------------------------------------------------------------------------
# Obter o texto: ficheiro local ou endereço URL
# ---------------------------------------------------------------------------

def e_url(origem):
    return origem.lower().startswith(("http://", "https://"))


def descodificar(conteudo):
    """Bytes -> texto: UTF-8 (com ou sem BOM) e, se falhar, Windows-1252 (o do Excel)."""
    try:
        return conteudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        return conteudo.decode("cp1252")


def ler_texto(origem):
    """Devolve o texto de um ficheiro local ou de um endereço http(s)."""
    if e_url(origem):
        pedido = urllib.request.Request(origem, headers={"User-Agent": "LP-TP3-dashboard/1.0"})
        try:
            with urllib.request.urlopen(pedido, timeout=TEMPO_LIMITE) as resposta:
                return descodificar(resposta.read())
        except (urllib.error.URLError, TimeoutError, ValueError) as erro:
            raise ErroLeitura(f"não foi possível obter {origem}: {erro}") from None
    try:
        with open(origem, "rb") as f:
            return descodificar(f.read())
    except OSError as erro:
        raise ErroLeitura(f"não foi possível abrir {origem}: {erro.strerror}") from None


# ---------------------------------------------------------------------------
# Números e datas
# ---------------------------------------------------------------------------

def interpretar_numero(texto):
    """Converte o texto de uma célula num float; devolve None se for um valor em falta.

    O separador decimal é o ÚLTIMO de '.' e ',' quando aparecem os dois
    ('1.234,5' e '1,234.5' dão 1234.5). Com uma só vírgula, é decimal ('2,5').
    Espaços (normais ou não separáveis) são separadores de milhares.
    Lança ValueError se o texto não for um número.
    """
    t = texto.strip().replace("\u00a0", "").replace("\u202f", "").replace(" ", "")
    if t.lower() in VALORES_EM_FALTA:
        return None
    if "," in t and "." in t:
        if t.rfind(",") > t.rfind("."):
            t = t.replace(".", "").replace(",", ".")
        else:
            t = t.replace(",", "")
    elif "," in t:
        if t.count(",") == 1:
            t = t.replace(",", ".")
        else:
            t = t.replace(",", "")
    elif t.count(".") > 1:
        t = t.replace(".", "")
    return float(t)


def e_numero(texto):
    try:
        return interpretar_numero(texto) is not None
    except ValueError:
        return False


def ultimo_dia(ano, mes):
    return calendar.monthrange(ano, mes)[1]


def data_iso(ano, mes, dia=None):
    """Texto AAAA-MM-DD; sem dia, usa o último dia do mês (fim do período)."""
    if not (1800 <= ano <= 2200 and 1 <= mes <= 12):
        return None
    if dia is None:
        dia = ultimo_dia(ano, mes)
    if not 1 <= dia <= ultimo_dia(ano, mes):
        return None
    return f"{ano:04d}-{mes:02d}-{dia:02d}"


def so_digitos(texto):
    return texto != "" and texto.isdigit()


def numero_trimestre(texto):
    """True se o texto for o número de um trimestre (1 a 4)."""
    return so_digitos(texto) and 1 <= int(texto) <= 4


def interpretar_data(texto):
    """Converte o texto de uma data numa data ISO (fim do período), ou devolve None.

    Exemplos: '2025' -> '2025-12-31' ; '2025T3' e '3T 2025' -> '2025-09-30' ;
              '2025-09' e 'set 2025' -> '2025-09-30' ; '31/12/2025' -> '2025-12-31'.
    """
    t = texto.strip().lower().replace("/", "-").replace(".", "-")
    t = " ".join(t.split())                             # espaços repetidos -> um só
    if so_digitos(t) and len(t) == 4:                   # ano
        return data_iso(int(t), 12)
    partes = t.replace(" ", "-").split("-")
    partes = [p for p in partes if p != ""]
    # Trimestres: 2025t3, 2025q3, 3t2025 (uma parte) ou 2025 t3, 3t 2025, t3 2025, q3 2025 (duas)
    if len(partes) == 1:
        for letra in ("t", "q"):
            if letra in partes[0]:
                a, b = partes[0].split(letra, 1)
                for ano_txt, tri_txt in ((a, b), (b, a)):
                    if so_digitos(ano_txt) and len(ano_txt) == 4 and numero_trimestre(tri_txt):
                        return data_iso(int(ano_txt), 3 * int(tri_txt))
    if len(partes) == 2:
        for ano_txt, outro in ((partes[0], partes[1]), (partes[1], partes[0])):
            if so_digitos(ano_txt) and len(ano_txt) == 4:
                for letra in ("t", "q"):
                    if outro.startswith(letra) and numero_trimestre(outro[1:]):
                        return data_iso(int(ano_txt), 3 * int(outro[1:]))
                    if outro.endswith(letra) and numero_trimestre(outro[:-1]):
                        return data_iso(int(ano_txt), 3 * int(outro[:-1]))
    if len(partes) == 2:
        a, b = partes
        if a[:3] in MESES and so_digitos(b) and len(b) == 4:          # set 2025
            return data_iso(int(b), MESES[a[:3]])
        if so_digitos(a) and so_digitos(b):
            if len(a) == 4:                                           # 2025-09
                return data_iso(int(a), int(b))
            if len(b) == 4:                                           # 09-2025
                return data_iso(int(b), int(a))
    if len(partes) == 3 and all(so_digitos(p) for p in partes):
        a, b, c = partes
        if len(a) == 4:                                               # 2025-12-31
            return data_iso(int(a), int(b), int(c))
        if len(c) == 4:                                               # 31-12-2025
            return data_iso(int(c), int(b), int(a))
    return None


def sem_acentos(texto):
    """'Exportações' -> 'exportacoes' (para comparar nomes sem ligar a acentos e maiúsculas)."""
    decomposto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in decomposto if unicodedata.category(c) != "Mn")


# ---------------------------------------------------------------------------
# CSV
# ---------------------------------------------------------------------------

def detetar_separador(linhas):
    """';' se aparecer nas linhas, senão tabulação, senão ','.

    Com vírgula decimal (o caso português) o separador tem de ser ';', por isso se
    há ';' é ele o separador; a vírgula só é separador quando não há alternativa.
    """
    texto = "\n".join(linhas[:50])
    if ";" in texto:
        return ";"
    if "\t" in texto:
        return "\t"
    return ","


def limpar(linha):
    """Tira espaços das células e as células vazias no fim da linha."""
    celulas = [c.strip() for c in linha]
    while celulas and celulas[-1] == "":
        celulas.pop()
    return celulas


def e_linha_de_dados(celulas):
    """Uma linha de dados começa por uma data e tem pelo menos um número nas outras células."""
    if len(celulas) < 2 or interpretar_data(celulas[0]) is None:
        return False
    for c in celulas[1:]:
        if e_numero(c):
            return True
    return False


def procurar_metadado(linhas, chaves):
    """Procura uma linha de informação 'Chave: valor' (ou 'Chave;valor') e devolve o valor.

    'chaves' são os começos aceites, sem acentos e em minúsculas, por exemplo
    ("unidade", "unit"). Devolve "" se não encontrar.
    """
    for celulas in linhas:
        if not celulas:
            continue
        baixo = sem_acentos(celulas[0])
        if baixo.startswith(chaves):
            partes = celulas[0].split(":", 1)
            if len(partes) == 2 and partes[1].strip():
                return partes[1].strip()
            if len(celulas) > 1:
                return celulas[1]
    return ""


ROTULOS_NOMES = ("serie", "series", "descricao", "description", "nome", "name", "titulo",
                 "title", "indicador")
ROTULOS_CODIGOS = ("codigo", "code", "id")
ROTULOS_UNIDADES = ("unidade", "unit")


def tabela_larga(linhas, origem):
    """Uma coluna de datas e uma coluna por série (com uma ou mais linhas de cabeçalho).

    As linhas de cabeçalho são as linhas com 2 ou mais células logo acima da primeira
    linha de dados. Cada uma é reconhecida pela primeira célula:
      'Série', 'Descrição', 'Nome', ... -> nomes das séries (têm prioridade)
      'Código', 'Code', 'Id' (ou só números inteiros) -> códigos do BPstat
      'Unidade', 'Unit' -> unidade de cada série
      outra (por exemplo 'Data') -> nomes, se ainda não houver nomes.
    """
    inicio = None
    for i in range(len(linhas)):
        if e_linha_de_dados(linhas[i]):
            inicio = i
            break
    if inicio is None:
        return None
    colunas = max(len(l) for l in linhas[inicio:])
    cabecalho = []
    k = inicio - 1
    while k >= 0 and len(linhas[k]) >= 2:
        cabecalho.insert(0, linhas[k])
        k -= 1
    unidade_geral = procurar_metadado(linhas[:inicio], ROTULOS_UNIDADES)
    nomes = None
    nomes_explicitos = False
    codigos = [""] * colunas
    unidades = None
    for linha in cabecalho:
        celulas = linha + [""] * (colunas - len(linha))
        primeira = sem_acentos(celulas[0])
        resto = [c for c in celulas[1:] if c != ""]
        if primeira.startswith(ROTULOS_CODIGOS) or (resto and all(so_digitos(c) for c in resto)):
            codigos = celulas
        elif primeira.startswith(ROTULOS_UNIDADES):
            unidades = celulas
        elif primeira.startswith(ROTULOS_NOMES):
            nomes = celulas
            nomes_explicitos = True
        elif not nomes_explicitos and nomes is None:
            nomes = celulas
    if nomes is None:
        nomes = [""] * colunas
    pontos = [[] for _ in range(colunas)]
    for linha in linhas[inicio:]:
        if len(linha) == 0:
            continue
        data = interpretar_data(linha[0])
        if data is None:
            continue                                  # notas de rodapé, linhas em branco, ...
        for j in range(1, colunas):
            texto = linha[j] if j < len(linha) else ""
            try:
                valor = interpretar_numero(texto)
            except ValueError:
                valor = None                          # coluna de texto (ex.: estado 'F')
            pontos[j].append((data, valor))
    series = []
    for j in range(1, colunas):
        if any(valor is not None for _, valor in pontos[j]):
            nome = nomes[j] if nomes[j] else f"Série {j} de {origem}"
            unidade = unidades[j] if unidades and unidades[j] else unidade_geral
            series.append(criar_serie(nome, pontos[j], codigos[j], unidade, origem))
    return series


def transpor(linhas):
    """Troca linhas por colunas (para tabelas com uma linha por série)."""
    colunas = max(len(l) for l in linhas)
    completas = [l + [""] * (colunas - len(l)) for l in linhas]
    return [[completas[i][j] for i in range(len(completas))] for j in range(colunas)]


def tabela_transposta(linhas, origem):
    """Uma linha por série: procura uma linha de cabeçalho cujas células (da 2.ª em diante)
    são quase todas datas, e lê a tabela transposta como uma tabela larga."""
    for i in range(len(linhas)):
        celulas = linhas[i][1:]
        datas = [c for c in celulas if interpretar_data(c) is not None]
        if len(celulas) >= 2 and len(datas) >= 0.8 * len(celulas):
            bloco = [l for l in linhas[i:] if len(l) >= 2]
            return tabela_larga(transpor(bloco), origem)
    return None


def tabela_longa(linhas, origem):
    """Colunas data, série e valor: uma linha por observação (cabeçalho com 'valor'/'value')."""
    for i in range(len(linhas)):
        nomes = [sem_acentos(c) for c in linhas[i]]
        if "valor" in nomes or "value" in nomes or "obs_value" in nomes:
            col_valor = next(k for k in range(len(nomes)) if nomes[k] in ("valor", "value",
                                                                           "obs_value"))
            col_data = None
            for k in range(len(nomes)):
                if nomes[k] in ("data", "date", "periodo", "period", "time_period",
                                "reference_date", "tempo"):
                    col_data = k
            if col_data is None:
                return None
            col_serie = None
            for k in range(len(nomes)):
                if any(p in nomes[k] for p in ("serie", "series", "indicador", "descricao",
                                               "label", "nome")):
                    col_serie = k
                    break
            pontos = {}                                  # nome da série -> lista de pontos
            for linha in linhas[i + 1:]:
                if len(linha) <= max(col_valor, col_data):
                    continue
                data = interpretar_data(linha[col_data])
                if data is None:
                    continue
                try:
                    valor = interpretar_numero(linha[col_valor])
                except ValueError:
                    continue
                if col_serie is not None and col_serie < len(linha):
                    nome = linha[col_serie]
                else:
                    nome = procurar_metadado(linhas[:i], ROTULOS_NOMES) or f"Série de {origem}"
                pontos.setdefault(nome, []).append((data, valor))
            codigo = procurar_metadado(linhas[:i], ROTULOS_CODIGOS) if len(pontos) == 1 else ""
            unidade = procurar_metadado(linhas[:i], ROTULOS_UNIDADES)
            return [criar_serie(nome, pontos[nome], codigo, unidade, origem) for nome in pontos]
    return None


def ler_csv(texto, origem="dados"):
    """Lê as séries de um texto CSV em qualquer das três arrumações; lança ErroLeitura."""
    linhas_texto = texto.splitlines()
    separador = detetar_separador(linhas_texto)
    linhas = [limpar(l) for l in csv.reader(linhas_texto, delimiter=separador)]
    for leitor in (tabela_longa, tabela_larga, tabela_transposta):
        series = leitor(linhas, origem)
        if series:
            return series
    raise ErroLeitura("não foram encontradas datas com valores numéricos "
                      "(veja o formato aceite no início de leitura.py)")


# ---------------------------------------------------------------------------
# JSON-stat (API do BPstat)
# ---------------------------------------------------------------------------

def ler_jsonstat(texto, origem="dados"):
    """Lê um 'dataset' JSON-stat 2.0 e devolve uma série por combinação de categorias.

    Os valores estão num só array (ou dicionário índice -> valor) com todas as
    dimensões "achatadas": o índice de uma combinação (i_0, i_1, ..., i_k) é
    i_0 * passo_0 + i_1 * passo_1 + ... , em que passo_d é o produto dos tamanhos
    das dimensões que vêm depois de d (ordem de linhas, como numa matriz).
    """
    try:
        dados = json.loads(texto)
    except json.JSONDecodeError as erro:
        raise ErroLeitura(f"JSON inválido: {erro}") from None
    if dados.get("class") == "collection" or "id" not in dados or "size" not in dados:
        raise ErroLeitura("o JSON não é um 'dataset' JSON-stat (use o endereço de um dataset)")
    ids = dados["id"]
    tamanhos = dados["size"]
    dimensoes = dados["dimension"]
    tempo = dados.get("role", {}).get("time", ["reference_date"])[0]
    if tempo not in ids:
        raise ErroLeitura("o dataset não tem uma dimensão de tempo")
    passos = [1] * len(ids)
    for d in range(len(ids) - 2, -1, -1):
        passos[d] = passos[d + 1] * tamanhos[d + 1]
    valores = dados["value"]
    if isinstance(valores, list):
        valores = {str(i): valores[i] for i in range(len(valores)) if valores[i] is not None}

    def categorias(dim):
        indice = dimensoes[dim]["category"].get("index", [])
        if isinstance(indice, dict):                    # {"id": posição}
            indice = sorted(indice, key=indice.get)
        return indice

    def rotulo(dim, categoria):
        return dimensoes[dim]["category"].get("label", {}).get(categoria, categoria)

    # Séries do BPstat (extension.series): combinação de categorias -> (id, nome)
    nomes_bpstat = {}
    for s in dados.get("extension", {}).get("series", []):
        chave = tuple(sorted((str(dc["dimension_id"]), str(dc["category_id"]))
                             for dc in s.get("dimension_category", [])))
        nomes_bpstat[chave] = (str(s.get("id", "")), s.get("label", ""))

    outras = [d for d in ids if d != tempo]
    datas = [interpretar_data(c) or c for c in categorias(tempo)]
    p_tempo = passos[ids.index(tempo)]
    unidade_dim = next((d for d in outras if "unidade" in sem_acentos(dimensoes[d].get("label", ""))
                        or "unit" in sem_acentos(dimensoes[d].get("label", ""))), None)
    series = []
    combinacoes = [[]]                                   # produto cartesiano das categorias
    for d in outras:
        combinacoes = [c + [k] for c in combinacoes for k in range(len(categorias(d)))]
    for combinacao in combinacoes:
        base = sum(combinacao[n] * passos[ids.index(outras[n])] for n in range(len(outras)))
        pontos = []
        for t in range(len(datas)):
            valor = valores.get(str(base + t * p_tempo))
            if valor is not None:
                pontos.append((datas[t], float(valor)))
        if not pontos:
            continue                                     # combinação sem dados
        cats = {outras[n]: categorias(outras[n])[combinacao[n]] for n in range(len(outras))}
        chave = tuple(sorted(cats.items()))
        codigo, nome = nomes_bpstat.get(chave, ("", ""))
        if not nome:
            nome = " | ".join(rotulo(d, cats[d]) for d in outras if len(categorias(d)) > 1) \
                or dados.get("label", "Série")
        unidade = rotulo(unidade_dim, cats[unidade_dim]) if unidade_dim else ""
        series.append(criar_serie(nome, pontos, codigo, unidade, origem))
    if not series:
        raise ErroLeitura("o dataset JSON-stat não tem valores")
    return series


# ---------------------------------------------------------------------------
# Ponto de entrada
# ---------------------------------------------------------------------------

def nome_curto(origem):
    """Nome do ficheiro (ou o endereço sem os parâmetros) para identificar a origem."""
    if e_url(origem):
        return urllib.parse.urlsplit(origem).path.rstrip("/").split("/")[-1] or origem
    return origem.replace("\\", "/").split("/")[-1]


def carregar(origem):
    """Lê as séries de um ficheiro ou endereço (CSV ou JSON-stat, detetado pelo conteúdo)."""
    texto = ler_texto(origem)
    if texto.lstrip().startswith("{"):
        return ler_jsonstat(texto, nome_curto(origem))
    return ler_csv(texto, nome_curto(origem))


def url_series_bpstat(codigos, ano_inicio=None):
    """Endereços da API do BPstat com as observações das séries pedidas (números do BPstat).

    1.º pede a descrição das séries (/series/), que diz o domínio e o dataset de cada uma;
    2.º junta as séries do mesmo dataset num só endereço /domains/<d>/datasets/<ds>/.
    """
    lista = ",".join(str(c) for c in codigos)
    texto = ler_texto(f"{API_BPSTAT}/series/?lang=PT&series_ids={lista}")
    try:
        descricoes = json.loads(texto)
    except json.JSONDecodeError:
        raise ErroLeitura("resposta inesperada da API do BPstat") from None
    grupos = {}                                   # (domínio, dataset) -> lista de séries
    for s in descricoes:
        chave = (s["domain_ids"][0], s["dataset_id"])
        grupos.setdefault(chave, []).append(str(s["id"]))
    enderecos = []
    for (dominio, dataset), ids in grupos.items():
        url = (f"{API_BPSTAT}/domains/{dominio}/datasets/{dataset}/?lang=PT"
               f"&series_ids={','.join(ids)}")
        if ano_inicio is not None:
            url += f"&obs_since={ano_inicio}-01-01"
        enderecos.append(url)
    return enderecos

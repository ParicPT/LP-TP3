"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 4 - ferramenta auxiliar (não faz parte do dashboard)

Constrói os ficheiros de dados do exercício 4 a partir da resposta da API do BPstat
(JSON-stat), obtida no browser em 2026-12-20:

https://bpstat.bportugal.pt/data/v1/domains/54/datasets/ce3e4e50cda325537eff729ef64037cd/
    ?lang=PT&series_ids=12518356,12518358,12518359,12518348,12518349,12518350,12518352,
     12518343,12518324&obs_since=1995-01-01

O objeto "value" foi copiado tal como veio da API. Antes de escrever os ficheiros, o
script confirma a identidade das contas nacionais em todos os anos:
    PIB = C + G + FBC + X - M        (preços correntes)
e falha se alguma diferença for maior do que 0,002 M€ (arredondamento a 3 casas).
"""

import csv
import json
import os
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
# Pasta de destino: a indicada na linha de comando ou, por omissão, ../dados
DESTINO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PASTA, "..", "dados")

VALUE = {
    "61": 249859.399, "60": 245239.166, "59": 238797.754, "58": 231617.654, "57": 216493.745,
    "56": 205093.117, "55": 223424.255, "54": 217453.663, "53": 211230.221, "52": 204453.172,
    "51": 200436.149, "50": 197299.485, "49": 195847.488, "48": 197793.993, "47": 206144.715,
    "46": 209738.643, "45": 206156.419, "44": 212800.208, "43": 212123.01, "42": 206935.994,
    "41": 203626.987, "40": 202047.284, "39": 198496.703, "38": 200361.105, "37": 198828.288,
    "36": 195037.4, "35": 187868.024, "34": 180804.745, "33": 172510.505, "32": 165238.575,
    "31": 159644.245,
    "464": 131616.739, "463": 126899.693, "462": 124309.151, "461": 126570.948, "460": 95961.108,
    "459": 78910.615, "458": 92483.459, "457": 88268.122, "456": 81850.119, "455": 73000.228,
    "454": 71662.021, "453": 69336.28, "452": 65653.043, "451": 64411.467, "450": 68051.806,
    "449": 67738.385, "448": 59990.581, "447": 73100.198, "446": 68003.21, "445": 63494.289,
    "444": 56857.534, "443": 54105.335, "442": 49329.68, "441": 50228.848, "440": 51125.576,
    "439": 50400.586, "438": 44052.714, "437": 40643.173, "436": 35970.158, "435": 31760.01,
    "434": 29508.284,
    "216": 65630.621, "215": 59470.782, "214": 55430.581, "213": 52142.211, "212": 45322.462,
    "211": 39037.695, "210": 40256.034, "209": 37975.243, "208": 34109.084, "207": 29873.782,
    "206": 28591.59, "205": 26574.461, "204": 25061.21, "203": 26551.023, "202": 32903.372,
    "201": 38129.41, "200": 36561.184, "199": 42231.528, "198": 40536.466, "197": 38116.332,
    "196": 37035.714, "195": 36272.149, "194": 33763.155, "193": 36927.726, "192": 38230.837,
    "191": 36953.361, "190": 34718.233, "189": 31531.672, "188": 27142.616, "187": 23029.668,
    "186": 21539.015,
    "278": 64714.008, "277": 59605.499, "276": 55399.964, "275": 50189.88, "274": 44387.665,
    "273": 39193.938, "272": 39536.548, "271": 36548.599, "270": 33404.025, "269": 29311.592,
    "268": 28082.266, "267": 26169.8, "266": 25312.765, "265": 26760.862, "264": 32590.819,
    "263": 37137.636, "262": 37191.083, "261": 40928.99, "260": 39500.651, "259": 37463.228,
    "258": 36667.811, "257": 35662.765, "256": 34706.37, "255": 36860.405, "254": 37177.356,
    "253": 35959.962, "252": 32999.91, "251": 30453.171, "250": 26603.35, "249": 22478.121,
    "248": 20727.208,
    "340": 656.237, "339": -371.648, "338": -169.974, "337": 1779.465, "336": 802.632,
    "335": -245.607, "334": 584.436, "333": 1282.708, "332": 570.146, "331": 447.934,
    "330": 406.502, "329": 329.54, "328": -332.717, "327": -278.131, "326": 207.1,
    "325": 862.63, "324": -761.911, "323": 1156.324, "322": 913.786, "321": 509.38,
    "320": 227.74, "319": 502.383, "318": -1046.034, "317": -61.726, "316": 928.888,
    "315": 862.568, "314": 1609.164, "313": 988.436, "312": 459.531, "311": 470.4,
    "310": 742.111,
    "402": 133901.779, "401": 133012.416, "400": 127470.408, "399": 120714.07, "398": 89949.746,
    "397": 74896.775, "396": 93631.544, "395": 89538.012, "394": 83956.861, "393": 75214.117,
    "392": 72990.706, "391": 69595.217, "390": 67526.029, "389": 63578.725, "388": 60673.692,
    "387": 54007.72, "386": 47877.711, "385": 55989.462, "384": 54740.616, "383": 50472.363,
    "382": 42942.68, "381": 42122.64, "380": 39974.671, "379": 38594.232, "378": 37253.032,
    "377": 36218.807, "376": 31673.317, "375": 30434.691, "374": 27787.097, "373": 25048.899,
    "372": 23832.706,
    "30": 308538.234, "29": 291152.82, "28": 270352.615, "27": 243957.086, "26": 216493.745,
    "25": 201032.705, "24": 214489.895, "23": 204997.646, "22": 195509.136, "21": 186380.749,
    "20": 179392.709, "19": 173186.662, "18": 170675.649, "17": 168538.75, "16": 176318.001,
    "15": 179860.351, "14": 175416.437, "13": 179102.781, "12": 175483.401, "11": 166260.469,
    "10": 158552.704, "9": 152248.388, "8": 146067.858, "7": 142554.263, "6": 135775.009,
    "5": 128414.445, "4": 119603.305, "3": 111353.381, "2": 102330.96, "1": 94351.591,
    "0": 89028.557,
    "92": 188036.013, "91": 176844.212, "90": 166611.872, "89": 155215.342, "88": 137058.303,
    "87": 128047.069, "86": 136737.763, "85": 130983.574, "84": 125659.349, "83": 121508.141,
    "82": 117450.125, "81": 114534.257, "80": 111646.866, "79": 111963.388, "78": 116079.095,
    "77": 118450.248, "76": 113679.622, "75": 118731.476, "74": 113908.993, "73": 107485.619,
    "72": 102260.893, "71": 96959.159, "70": 92379.455, "69": 89473.615, "68": 85363.212,
    "67": 81498.505, "66": 75727.488, "65": 70206.884, "64": 65362.561, "63": 61353.083,
    "62": 57619.101,
    "154": 52586.56, "153": 48725.103, "152": 45148.905, "151": 42456.411, "150": 40124.342,
    "149": 37961.781, "148": 36348.013, "147": 34768.939, "146": 33633.961, "145": 32784.937,
    "144": 32022.309, "143": 31819.007, "142": 32094.587, "141": 30857.081, "140": 34713.648,
    "139": 37011.358, "138": 37288.501, "137": 35250.513, "136": 34300.536, "135": 33680.444,
    "134": 33170.951, "133": 30999.775, "132": 29280.257, "131": 27787.538, "130": 26053.504,
    "129": 24144.358, "128": 21536.981, "127": 19823.307, "126": 18008.844, "125": 16679.951,
    "124": 15546.019,
}

AGREGADOS = ["4261", "4205", "4206", "4207", "4208", "4202", "4210", "4213"]
ROTULOS_AGREGADOS = {
    "4202": "Variação de existências", "4205": "Consumo privado", "4206": "Consumo público",
    "4207": "Formação bruta de capital", "4208": "Formação bruta de capital fixo - Total",
    "4210": "Exportações de bens e serviços", "4213": "Importações de bens e serviços",
    "4261": "Produto interno bruto a preços de mercado",
}
METODOS = ["23", "19"]
DATAS = [f"{ano}-12-31" for ano in range(1995, 2026)]

# (série, agregado, método) exatamente como em extension.series da resposta da API
SERIES = [
    (12518324, "PIB a preços de mercado, dados anuais encadeados em volume", "4261", "19"),
    (12518343, "Importações de bens e serviços a preços correntes, valores anuais", "4213", "23"),
    (12518348, "Formação bruta de capital a preços correntes, valores anuais", "4207", "23"),
    (12518349, "Formação bruta de capital fixo a preços correntes, valores anuais", "4208", "23"),
    (12518350, "Variação de existências a preços correntes, valores anuais", "4202", "23"),
    (12518352, "Exportações de bens e serviços a preços correntes, valores anuais", "4210", "23"),
    (12518356, "PIB a preços de mercado a preços correntes, valores anuais", "4261", "23"),
    (12518358, "Consumo privado a preços correntes, valores anuais", "4205", "23"),
    (12518359, "Consumo público a preços correntes, valores anuais", "4206", "23"),
]


def indice(agregado, metodo, t):
    """Posição no array 'value' (ordem das dimensões: 2, ..., 28, ..., reference_date)."""
    return (AGREGADOS.index(agregado) * len(METODOS) + METODOS.index(metodo)) * len(DATAS) + t


def serie(agregado, metodo):
    return [VALUE[str(indice(agregado, metodo, t))] for t in range(len(DATAS))]


# --- 2) Ficheiros CSV (separador ';' e vírgula decimal, como no Excel português) ----
def numero_pt(valor):
    return f"{valor:.3f}".replace(".", ",")


def escrever_csv(nome, ids):
    """Uma coluna de datas e uma coluna por série, com 3 linhas de metadados no topo."""
    escolhidas = [s for s in SERIES if s[0] in ids]
    escolhidas.sort(key=lambda s: ids.index(s[0]))
    with open(os.path.join(DESTINO, nome), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Fonte: BPstat (Banco de Portugal), domínio 54 - PIB ótica da despesa"])
        w.writerow(["Unidade: Milhões de euros"])
        w.writerow([])
        w.writerow(["Data"] + [s[1] for s in escolhidas])
        w.writerow(["Código da série"] + [str(s[0]) for s in escolhidas])
        for t, data in enumerate(DATAS):
            w.writerow([data] + [numero_pt(serie(s[2], s[3])[t]) for s in escolhidas])


def main():
    """Verifica os valores copiados da API e escreve o JSON-stat e os ficheiros CSV."""
    os.makedirs(DESTINO, exist_ok=True)
    # --- Verificação da cópia: a identidade tem de bater em todos os anos --------------
    pib, c, g = serie("4261", "23"), serie("4205", "23"), serie("4206", "23")
    fbc, x, m = serie("4207", "23"), serie("4210", "23"), serie("4213", "23")
    pior = 0.0
    for t in range(len(DATAS)):
        diferenca = (c[t] + g[t] + fbc[t] + x[t] - m[t]) - pib[t]
        pior = max(pior, abs(diferenca))
        if abs(diferenca) > 0.002:
            sys.exit(f"ERRO {DATAS[t]}: C+G+FBC+X-M difere do PIB em {diferenca:.3f}")
    print(f"Identidade PIB = C+G+FBC+X-M confirmada em {len(DATAS)} anos (maior diferença {pior:.4f} M€)")
    assert len(VALUE) == 9 * 31, len(VALUE)
    volume_2021 = VALUE[str(indice("4261", "19", DATAS.index("2021-12-31")))]
    assert volume_2021 == pib[DATAS.index("2021-12-31")], "ano de referência do volume deveria ser 2021"
    print("PIB em volume = PIB nominal em 2021 (ano de referência dos dados encadeados)")

    # --- 1) Ficheiro JSON-stat (mesma estrutura da resposta da API) --------------------
    dimensao = {
        "2": {"label": "Agregados de despesa",
              "category": {"index": AGREGADOS, "label": ROTULOS_AGREGADOS}},
        "18": {"label": "Fonte", "category": {"index": ["4308"],
                                              "label": {"4308": "Instituto Nacional de Estatística"}}},
        "19": {"label": "Fluxos, posições e preços", "category": {"index": ["7"],
                                                                  "label": {"7": "Transações"}}},
        "28": {"label": "Método de valorização",
               "category": {"index": METODOS, "label": {"19": "Dados encadeados em volume",
                                                        "23": "Preços correntes"}}},
        "29": {"label": "Métrica", "category": {"index": ["3609"], "label": {"3609": "Valor"}}},
        "40": {"label": "Periodicidade", "category": {"index": ["4267"], "label": {"4267": "Anual"}}},
        "63": {"label": "Território de referência",
               "category": {"index": ["349"], "label": {"349": "Portugal"}}},
        "70": {"label": "Unidade de medida",
               "category": {"index": ["3331"], "label": {"3331": "Milhões de euros"}}},
        "reference_date": {"label": "Data", "category": {"index": DATAS}},
    }
    series_ext = []
    for ident, rotulo, agregado, metodo in SERIES:
        series_ext.append({
            "id": ident, "label": rotulo,
            "dimension_category": [
                {"dimension_id": 2, "category_id": int(agregado)},
                {"dimension_id": 18, "category_id": 4308}, {"dimension_id": 19, "category_id": 7},
                {"dimension_id": 28, "category_id": int(metodo)},
                {"dimension_id": 29, "category_id": 3609}, {"dimension_id": 40, "category_id": 4267},
                {"dimension_id": 63, "category_id": 349}, {"dimension_id": 70, "category_id": 3331}],
        })
    dataset = {
        "version": "2.0",
        "label": "Agregados de despesa; Fonte; Fluxos, posições e preços; Método de valorização; "
                 "Métrica; Periodicidade; Território de referência; Unidade de medida",
        "id": ["2", "18", "19", "28", "29", "40", "63", "70", "reference_date"],
        "size": [8, 1, 1, 2, 1, 1, 1, 1, 31],
        "extension": {"num_series": 412, "obs_updated_at": "2026-12-07T17:00:00Z",
                      "series": series_ext},
        "value": VALUE,
        "status": {k: "F" for k in VALUE},
        "dimension": dimensao,
        "class": "dataset",
        "source": "Banco de Portugal",
        "role": {"time": ["reference_date"], "metric": ["29"], "geo": ["63"]},
    }
    with open(os.path.join(DESTINO, "bpstat_pib_despesa_api.json"), "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=1)

    # --- 2) Ficheiros CSV, um por conjunto de séries
    escrever_csv("pib_otica_despesa_anual.csv",
                 [12518356, 12518358, 12518359, 12518348, 12518352, 12518343])
    escrever_csv("investimento_fbc_fbcf_existencias.csv", [12518348, 12518349, 12518350])
    escrever_csv("pib_nominal_e_volume.csv", [12518356, 12518324])

    # Um ficheiro por série (para experimentar a leitura de ficheiros com uma só série)
    for ident, rotulo, agregado, metodo in SERIES:
        escrever_csv(f"serie_{ident}.csv", [ident])
    print("Ficheiros escritos em", DESTINO)
    for nome in sorted(os.listdir(DESTINO)):
        print("  ", nome, os.path.getsize(os.path.join(DESTINO, nome)), "bytes")


if __name__ == "__main__":
    main()

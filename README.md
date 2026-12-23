# Laboratório de Programação — Trabalho Prático 3

ISEL/ISCAL · Licenciatura em Informática e Economia dos Dados (LIED) · Inverno 2026/2027

**Afonso Aparicio** (n.º 55382)

Programação em Python com estruturas de dados, repositório e documentação. IDE usado: **PyCharm**
(JetBrains, versão gratuita); no TP2 usei o Spyder.

| Pasta | Exercício | Programa principal | Outros ficheiros |
| --- | --- | --- | --- |
| `ex1_mymath/` | 1. Biblioteca MyMath (Heron, séries de Taylor) | `ex1_principal.py` | `MyMath.py`, `ex1_comparacao.py` (comparação com `math`), `testes_mymath.py` |
| `ex2_jogo_do_galo/` | 2. Jogo do Galo 2.0 (computador com estratégia minimax) | `jogo_do_galo.py` | `galo_tabuleiro.py`, `galo_estrategia.py`, `galo_grafico.py`, `galo_experiencias.py`, `testes_galo.py` |
| `ex3_cinema/` | 3. Reservas em 5 salas com 3 sessões | `cinema.py` | `salas.csv` (configuração), `cinema_config.py`, `cinema_sala.py`, `cinema_centro.py`, `cinema_graficos.py`, `entrada.py`, `cinema_simulacao.py`, `testes_cinema.py` |
| `ex4_dashboard/` | 4. Economics Dashboard (dados do BPstat) | `dashboard.py` | `leitura.py`, `series.py`, `analises.py`, `graficos.py`, `pagina_html.py`, `dados/`, `ferramentas/construir_dados.py` (cria os ficheiros de `dados/`), `testes_dashboard.py` |


## Requisitos

- Python 3.10 ou mais recente
- matplotlib: `pip install -r requirements.txt`

## Como executar no PyCharm

1. *File → Open…* e escolher a pasta `LP-TP3`.
2. Em *Settings → Project → Python Interpreter*, escolher o interpretador e instalar o `matplotlib`
   (botão *+*), se ainda não estiver instalado.
3. Abrir o programa principal de um exercício (tabela acima) e executá-lo com *Run* (Shift+F10).
   Os dados são pedidos na consola *Run*; os gráficos abrem numa janela ou ficam gravados em `resultados/`.

Os programas encontram os seus ficheiros (por exemplo `salas.csv` e `dados/`) a partir da pasta onde
estão, por isso funcionam qualquer que seja a pasta de trabalho.

## Testes automáticos

```
python testes_todos.py
```

Corre os testes dos quatro exercícios (255 testes). Cada exercício tem também o seu ficheiro de testes,
que pode ser executado sozinho.

## Dados do Banco de Portugal (exercício 4)

Os ficheiros de `ex4_dashboard/dados/` têm séries anuais de 1995 a 2025, em milhões de euros, do
domínio 54 do BPstat, *PIB ótica da despesa* (<https://bpstat.bportugal.pt/dominios/54>), obtidas
através da API do BPstat em 20 de dezembro de 2026:

| Código | Série |
| --- | --- |
| 12518356 | PIB a preços de mercado a preços correntes |
| 12518358 | Consumo privado a preços correntes |
| 12518359 | Consumo público a preços correntes |
| 12518348 | Formação bruta de capital a preços correntes |
| 12518349 | Formação bruta de capital fixo a preços correntes |
| 12518350 | Variação de existências a preços correntes |
| 12518352 | Exportações de bens e serviços a preços correntes |
| 12518343 | Importações de bens e serviços a preços correntes |
| 12518324 | PIB a preços de mercado, dados anuais encadeados em volume |

O programa lê CSV com `;` ou `,`, vírgula ou ponto decimal, linhas de informação no topo e uma
coluna de datas com uma coluna por série (ou uma linha por série, ou colunas data/série/valor).
Também lê o formato JSON-stat da API do BPstat. Para usar outras séries: descarregar o CSV na página
da série no BPstat (botão de download) e escolher a opção 1, ou escrever os números das séries na
opção 2 (lê diretamente da API do BPstat; precisa de ligação à Internet).

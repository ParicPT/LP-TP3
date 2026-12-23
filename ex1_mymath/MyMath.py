"""
Laboratório de Programação (LP) - Trabalho Prático 3
Exercício 1 - Biblioteca de funções matemáticas MyMath

Funções disponibilizadas. Os nomes são os mesmos da biblioteca math do Python,
para que MyMath.sin(x) e math.sin(x) se possam comparar diretamente:

    sqrt(a)      raiz quadrada de a >= 0, pelo algoritmo de Heron (método da Babilónia)
    sin(x, n)    seno, pela série de Taylor com n termos
    cos(x, n)    cosseno, pela série de Taylor com n termos
    tan(x, n)    tangente   = sin(x, n) / cos(x, n)
    cot(x, n)    cotangente = cos(x, n) / sin(x, n)
    exp(x, n)    exponencial, pela série de Taylor com n termos

Organização (modularidade e reutilização de código):
  - heron(a) devolve todas as aproximações do método; sqrt(a) usa a última;
  - taylor_sin, taylor_cos e taylor_exp aplicam as fórmulas tal como estão escritas,
    com exatamente n termos (são as funções a verificar "à mão");
  - sin, cos e exp primeiro reduzem o argumento a um intervalo pequeno, onde a série
    converge depressa e sem perda de algarismos, e só depois chamam a série;
  - tan e cot não têm série própria: reutilizam sin e cos.
Para |x| <= pi (seno e cosseno) e |x| <= 1 (exponencial) não há redução, e o resultado
é exatamente o da série com n termos.

Esta biblioteca NÃO usa a biblioteca math: todas as contas são feitas aqui.
"""

PI = 3.141592653589793       # o float mais próximo de pi (o mesmo valor que math.pi)
DOIS_PI = 2 * PI
INFINITO = float("inf")
N_TERMOS = 20                # número de termos das séries, por omissão
TOLERANCIA = 1e-15           # tolerância RELATIVA do método de Heron
MAX_ITERACOES = 1100         # limite de segurança de Heron (chega para qualquer float, ver heron)


# ---------------------------------------------------------------------------
# Validação
# ---------------------------------------------------------------------------

def validar_termos(n):
    """Confirma que n (número de termos de uma série) é um inteiro >= 1.

    bool é excluído de propósito: em Python, True é um int (vale 1), mas
    sin(x, True) seria quase de certeza um engano de quem chama a função.
    """
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError(f"o número de termos tem de ser um inteiro >= 1 (recebido: {n!r})")


# ---------------------------------------------------------------------------
# (i) Raiz quadrada: algoritmo de Heron (método da Babilónia)
# ---------------------------------------------------------------------------

def heron(a, tolerancia=TOLERANCIA, max_iteracoes=MAX_ITERACOES):
    """Devolve a lista das aproximações sucessivas de raiz(a) pelo algoritmo de Heron.

    Ideia: se x é uma aproximação de raiz(a), então a / x fica do outro lado de
    raiz(a) (se x é grande demais, a / x é pequeno demais, e vice-versa). A média
    dos dois é uma aproximação melhor:
            x_novo = (x + a / x) / 2

    Ponto de partida: x0 = (a + 1) / 2, que é a primeira média quando se começa em
    x = 1. Pela desigualdade entre a média aritmética e a geométrica, x0 >= raiz(a),
    e a sucessão desce sempre em direção a raiz(a).

    Convergência: longe da solução, cada iteração quase divide x por 2; perto da
    solução é quadrática (o número de algarismos corretos quase duplica em cada
    iteração). No pior caso de um float (a perto de 1e308 ou de 1e-308) são cerca
    de 510 metades + 6 iterações finais, por isso MAX_ITERACOES = 1100 nunca corta
    uma raiz a meio; nos casos habituais bastam 5 a 25 iterações.

    Critério de paragem: variação RELATIVA |x_novo - x| <= tolerancia * x_novo.
    Uma tolerância absoluta (por exemplo 1e-15) seria grande demais para raiz(1e-20)
    e impossível de atingir para raiz(1e20), cujos floats vizinhos distam ~1e-6.
    """
    if a < 0:
        raise ValueError("raiz quadrada de um número negativo")
    if a == 0 or a == INFINITO or a != a:      # 0, infinito e NaN (a != a só é verdade para NaN)
        return [a]
    x = (a + 1) / 2
    aproximacoes = [x]
    for _ in range(max_iteracoes):
        x_novo = (x + a / x) / 2
        aproximacoes.append(x_novo)
        if abs(x_novo - x) <= tolerancia * x_novo:
            break
        x = x_novo
    return aproximacoes


def sqrt(a, tolerancia=TOLERANCIA, max_iteracoes=MAX_ITERACOES):
    """Raiz quadrada de a (a >= 0): a última aproximação do algoritmo de Heron."""
    return heron(a, tolerancia, max_iteracoes)[-1]


# ---------------------------------------------------------------------------
# (ii) Séries de Taylor (em torno de 0) com exatamente n termos
# ---------------------------------------------------------------------------
# Em vez de calcular cada termo com potências e fatoriais, cada termo obtém-se do
# anterior com uma multiplicação e uma divisão. Isto evita números enormes
# intermédios (30! tem 33 algarismos) e faz n termos em O(n) operações, em vez
# de O(n^2).

def taylor_sin(x, n=N_TERMOS):
    """sin(x) ~ x - x^3/3! + x^5/5! - ...  (n termos)

    termo_0 = x ;  termo_k = termo_(k-1) * (-x^2) / ((2k) * (2k + 1))
    """
    validar_termos(n)
    menos_x2 = -x * x
    termo = x
    soma = termo
    for k in range(1, n):
        termo = termo * menos_x2 / ((2 * k) * (2 * k + 1))
        soma += termo
    return soma


def taylor_cos(x, n=N_TERMOS):
    """cos(x) ~ 1 - x^2/2! + x^4/4! - ...  (n termos)

    termo_0 = 1 ;  termo_k = termo_(k-1) * (-x^2) / ((2k - 1) * (2k))
    """
    validar_termos(n)
    menos_x2 = -x * x
    termo = 1.0
    soma = termo
    for k in range(1, n):
        termo = termo * menos_x2 / ((2 * k - 1) * (2 * k))
        soma += termo
    return soma


def taylor_exp(x, n=N_TERMOS):
    """e^x ~ 1 + x + x^2/2! + x^3/3! + ...  (n termos)

    termo_0 = 1 ;  termo_k = termo_(k-1) * x / k
    """
    validar_termos(n)
    termo = 1.0
    soma = termo
    for k in range(1, n):
        termo = termo * x / k
        soma += termo
    return soma


# ---------------------------------------------------------------------------
# Redução do argumento
# ---------------------------------------------------------------------------

def reduzir_angulo(x):
    """Devolve r em [-pi, pi] com o mesmo seno e o mesmo cosseno que x.

    O seno e o cosseno repetem-se de 2*pi em 2*pi, por isso tira-se a x o número
    inteiro de voltas k mais próximo de x / (2*pi):  r = x - k * 2*pi.
    Se |x| <= pi, k = 0 e r = x (não há redução).

    Limite: 2*pi não tem representação exata num float (erro ~2e-16), e esse erro é
    multiplicado por k. Para x = 100 o erro de r anda pelos 1e-15; para x muito
    grande (1e16 ou mais) a redução perde todos os algarismos. As bibliotecas a
    sério (como math) guardam pi com centenas de bits para evitar isto.
    """
    if x != x or x == INFINITO or x == -INFINITO:
        raise ValueError("o ângulo tem de ser um número finito")
    k = round(x / DOIS_PI)
    return x - k * DOIS_PI


def reduzir_exponencial(x):
    """Divide x por 2 até |r| <= 1 e devolve (r, m), com x = r * 2^m.

    Serve para usar  e^x = (e^r)^(2^m):  calcula-se a série num valor pequeno r
    (poucos termos chegam e não há parcelas enormes a anular-se) e depois eleva-se
    o resultado ao quadrado m vezes. A divisão por 2 é exata em binário.
    """
    r = x
    m = 0
    while abs(r) > 1:
        r = r / 2
        m += 1
    return r, m


# ---------------------------------------------------------------------------
# Funções da biblioteca
# ---------------------------------------------------------------------------

def sin(x, n=N_TERMOS):
    """Seno de x (radianos): série de Taylor com n termos, depois de reduzir x a [-pi, pi]."""
    return taylor_sin(reduzir_angulo(x), n)


def cos(x, n=N_TERMOS):
    """Cosseno de x (radianos): série de Taylor com n termos, depois de reduzir x a [-pi, pi]."""
    return taylor_cos(reduzir_angulo(x), n)


def tan(x, n=N_TERMOS):
    """Tangente de x (radianos): sin(x) / cos(x), as duas calculadas com n termos."""
    c = cos(x, n)
    if c == 0:
        raise ValueError("tan(x) não está definida quando cos(x) = 0")
    return sin(x, n) / c


def cot(x, n=N_TERMOS):
    """Cotangente de x (radianos): cos(x) / sin(x), as duas calculadas com n termos.

    A biblioteca math não tem cotangente; para comparar usa-se 1 / math.tan(x).
    """
    s = sin(x, n)
    if s == 0:
        raise ValueError("cot(x) não está definida quando sin(x) = 0 (x = k * pi)")
    return cos(x, n) / s


def exp(x, n=N_TERMOS):
    """e^x: série de Taylor com n termos aplicada a r = x / 2^m (|r| <= 1), e depois
    o resultado é elevado ao quadrado m vezes.

    Para valores muito grandes (x > ~709) o resultado ultrapassa o maior float e
    a função devolve inf (math.exp lança OverflowError nesse caso).
    """
    validar_termos(n)
    if x != x or x == INFINITO:     # NaN e +infinito: dividir por 2 nunca os torna pequenos
        return x
    if x == -INFINITO:
        return 0.0
    r, m = reduzir_exponencial(x)
    resultado = taylor_exp(r, n)
    for _ in range(m):
        resultado = resultado * resultado
    return resultado

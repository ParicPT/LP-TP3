"""
Laboratório de Programação (LP) - Trabalho Prático 3
Corre os testes automáticos dos quatro exercícios e mostra o resumo.

Cada exercício está numa pasta própria e os seus testes são corridos dentro dessa
pasta (como quando se corre o programa no PyCharm), num processo Python separado.
"""

import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
TESTES = [
    ("Exercício 1 - MyMath", "ex1_mymath", "testes_mymath.py"),
    ("Exercício 2 - Jogo do Galo 2.0", "ex2_jogo_do_galo", "testes_galo.py"),
    ("Exercício 3 - Salas de cinema", "ex3_cinema", "testes_cinema.py"),
    ("Exercício 4 - Economics Dashboard", "ex4_dashboard", "testes_dashboard.py"),
]


def main():
    ambiente = dict(os.environ, MPLBACKEND="Agg")       # gráficos sem janelas durante os testes
    tudo_ok = True
    resumo = []
    for nome, pasta, ficheiro in TESTES:
        processo = subprocess.run([sys.executable, ficheiro], cwd=os.path.join(RAIZ, pasta),
                                  capture_output=True, text=True, env=ambiente)
        linhas = processo.stdout.strip().splitlines()
        ultima = linhas[-1] if linhas else "(sem resultado)"
        falhas = [l for l in linhas if l.strip().startswith("FALHA")]
        ok = processo.returncode == 0
        tudo_ok = tudo_ok and ok
        resumo.append((nome, ultima, ok))
        for falha in falhas:
            print(f"[{pasta}] {falha.strip()}")
        if processo.returncode != 0 and processo.stderr:
            print(processo.stderr)
    print("=== Testes automáticos do TP3 ===")
    for nome, ultima, ok in resumo:
        print(f"  {'OK   ' if ok else 'FALHA'} {nome:<36} {ultima}")
    return 0 if tudo_ok else 1


if __name__ == "__main__":
    sys.exit(main())

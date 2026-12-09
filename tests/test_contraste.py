import math
import sympy as sp
from nucleo.binomial import (
    formula_multiplicativa,
    pascal_dp_filas,
    pascal_memorizacion,
    pascal_recursivo,
)
from nucleo.lucas import teorema_lucas


def test_contraste_rejilla_con_math_y_sympy():
    for n in range(15):
        for k in range(n + 1):
            esperado_math = math.comb(n, k)
            esperado_sympy = int(sp.binomial(n, k))
            assert esperado_math == esperado_sympy

            assert pascal_recursivo(n, k).valor == esperado_math
            assert pascal_memorizacion(n, k).valor == esperado_math
            assert pascal_dp_filas(n, k).valor == esperado_math
            assert formula_multiplicativa(n, k).valor == esperado_math

    for n in [25, 50, 120, 250, 500]:
        for k in [0, 1, 7, n // 3, n // 2, n - 1, n]:
            esperado = math.comb(n, k)
            assert pascal_memorizacion(n, k).valor == esperado
            assert pascal_dp_filas(n, k).valor == esperado
            assert formula_multiplicativa(n, k).valor == esperado


def test_contraste_lucas_con_sympy():
    primos = [2, 3, 5, 11, 101]
    casos = [(100, 45), (999, 432), (4500, 2111), (10000, 3333)]
    for p in primos:
        for n, k in casos:
            esperado = int(sp.binomial(n, k)) % p
            assert teorema_lucas(n, k, p).valor == esperado

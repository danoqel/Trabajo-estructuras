import pytest
from nucleo.binomial import (
    construir_arbol_llamadas,
    formula_multiplicativa,
    pascal_dp_filas,
    pascal_memorizacion,
    pascal_recursivo,
)
from nucleo.identidades import verificar_todas_identidades
from nucleo.inclusion_exclusion import (
    contar_soluciones_pie,
    enumerar_soluciones_acotadas,
)
from nucleo.lucas import teorema_lucas
from nucleo.polinomios import desarrollar_binomio, desarrollar_trinomio


def test_validacion_minima_llamadas_pascal():
    res = pascal_recursivo(6, 3)
    assert res.valor == 20
    assert res.llamadas == 39

    for n in range(11):
        for k in range(n + 1):
            r = pascal_recursivo(n, k)
            assert r.llamadas == 2 * r.valor - 1

    _, total, repetidas = construir_arbol_llamadas(6, 3)
    assert total == 39
    assert repetidas == 24


def test_teorema_lucas_casos_conocidos():
    # C(1000, 300) mod 13 = 10
    res = teorema_lucas(1000, 300, 13)
    assert res.valor == 10

    res_cero = teorema_lucas(10, 4, 3)
    assert res_cero.valor == 0

    with pytest.raises(ValueError):
        teorema_lucas(10, 3, 9)


def test_desarrollo_binomio_y_trinomio():
    b = desarrollar_binomio(4)
    assert b["numero_terminos"] == 5
    assert b["suma_coeficientes"] == 16
    assert b["texto"] == "a^4 + 4a^3b + 6a^2b^2 + 4ab^3 + b^4"

    t = desarrollar_trinomio(3)
    assert t["numero_terminos"] == 10
    assert t["suma_coeficientes"] == 27


def test_todas_identidades():
    resultados = verificar_todas_identidades(n=9, k=4, m=6, r=5)
    assert len(resultados) == 5
    assert all(item["cumple"] for item in resultados)


def test_inclusion_exclusion_vs_enumeracion():
    limites = [(1, 4), (0, 5), (2, 6)]
    pie = contar_soluciones_pie(10, limites)
    enum = enumerar_soluciones_acotadas(10, limites)
    assert pie.total_soluciones == enum.total_soluciones == 17

    pie_vacio = contar_soluciones_pie(25, limites)
    enum_vacio = enumerar_soluciones_acotadas(25, limites)
    assert pie_vacio.total_soluciones == enum_vacio.total_soluciones == 0

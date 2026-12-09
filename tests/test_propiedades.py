from hypothesis import given, strategies as st
from nucleo.binomial import (
    formula_multiplicativa,
    pascal_dp_filas,
    pascal_memorizacion,
)
from nucleo.identidades import (
    verificar_palo_hockey,
    verificar_pascal,
    verificar_simetria,
    verificar_suma_fila,
    verificar_vandermonde,
)
from nucleo.inclusion_exclusion import (
    contar_soluciones_pie,
    enumerar_soluciones_acotadas,
)
from nucleo.lucas import teorema_lucas


@given(n=st.integers(min_value=0, max_value=80), k=st.integers(min_value=0, max_value=80))
def test_propiedad_equivalencia_metodos_y_simetria(n: int, k: int):
    if k > n:
        k = n
    r_memo = pascal_memorizacion(n, k).valor
    r_dp = pascal_dp_filas(n, k).valor
    r_mult = formula_multiplicativa(n, k).valor

    assert r_memo == r_dp == r_mult
    assert verificar_simetria(n, k)["cumple"]
    assert verificar_suma_fila(n)["cumple"]
    assert verificar_palo_hockey(n, k)["cumple"]
    if 1 <= k <= n - 1:
        assert verificar_pascal(n, k)["cumple"]


@given(
    m=st.integers(min_value=0, max_value=25),
    n=st.integers(min_value=0, max_value=25),
    r=st.integers(min_value=0, max_value=50),
)
def test_propiedad_vandermonde(m: int, n: int, r: int):
    if r <= m + n:
        assert verificar_vandermonde(m, n, r)["cumple"]


@given(
    n=st.integers(min_value=0, max_value=500),
    k=st.integers(min_value=0, max_value=500),
    p=st.sampled_from([2, 3, 5, 7, 11, 13, 29, 97]),
)
def test_propiedad_teorema_lucas(n: int, k: int, p: int):
    if k > n:
        k = n
    exacto_mod = formula_multiplicativa(n, k).valor % p
    lucas_mod = teorema_lucas(n, k, p).valor
    assert lucas_mod == exacto_mod


@given(
    n=st.integers(min_value=0, max_value=14),
    limites=st.lists(
        st.tuples(st.integers(0, 3), st.integers(3, 6)),
        min_size=1,
        max_size=4,
    ),
)
def test_propiedad_pie_coincide_con_enumeracion(n: int, limites: list[tuple[int, int]]):
    pie = contar_soluciones_pie(n, limites)
    enum = enumerar_soluciones_acotadas(n, limites)
    assert pie.total_soluciones == enum.total_soluciones

import math
from pathlib import Path
import random
import statistics
import time

import numpy as np
import pandas as pd
from scipy import stats
import sympy as sp

from nucleo.binomial import (
    formula_multiplicativa,
    pascal_dp_filas,
    pascal_memorizacion,
    pascal_recursivo,
)
from nucleo.lucas import teorema_lucas
from experimentos.generar_figuras import (
    generar_figura_1_arbol_llamadas,
    generar_figura_2_triangulo_modulo,
    generar_figura_3_complejidad,
)

DIR_DATOS = Path(__file__).resolve().parent.parent / "datos"
SEMILLA = 42
REPETICIONES = 30


def _medir_tiempo_ms(funcion, *args, repeticiones: int = REPETICIONES) -> float:
    tiempos = []
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        funcion(*args)
        t1 = time.perf_counter()
        tiempos.append((t1 - t0) * 1000.0)
    return statistics.median(tiempos)


def _contar_digitos_base_p(numero: int, p: int) -> int:
    if numero == 0:
        return 1
    digitos = 0
    actual = numero
    while actual > 0:
        digitos += 1
        actual //= p
    return digitos


def _regresion_loglog(x_vals: np.ndarray, y_vals: np.ndarray, etiqueta: str, esperado: float) -> dict:
    log_x = np.log10(x_vals.astype(float))
    log_y = np.log10(y_vals.astype(float))
    res = stats.linregress(log_x, log_y)
    grados_libertad = len(log_x) - 2
    t_critico = stats.t.ppf(0.975, df=grados_libertad)
    margen = t_critico * res.stderr
    return {
        "metodo": etiqueta,
        "pendiente_empirica": round(float(res.slope), 4),
        "ic_95_inferior": round(float(res.slope - margen), 4),
        "ic_95_superior": round(float(res.slope + margen), 4),
        "pendiente_teorica": esperado,
        "r_cuadrado": round(float(res.rvalue ** 2), 6),
        "p_valor": float(res.pvalue),
    }


def ejecutar_todo() -> None:
    random.seed(SEMILLA)
    np.random.seed(SEMILLA)
    DIR_DATOS.mkdir(parents=True, exist_ok=True)

    print("[1/4] Ejecutando experimento de recursión de Pascal (n = 2..20)...")
    filas_rec = []
    for n in range(2, 21):
        k = n // 2
        res_rec = pascal_recursivo(n, k)
        ref = math.comb(n, k)
        assert res_rec.valor == ref
        assert res_rec.llamadas == 2 * ref - 1
        t_ms = _medir_tiempo_ms(pascal_recursivo, n, k, repeticiones=REPETICIONES)
        filas_rec.append(
            {
                "n": n,
                "k": k,
                "valor": res_rec.valor,
                "llamadas_recursivo": res_rec.llamadas,
                "teorico_llamadas": 2 * ref - 1,
                "operaciones_recursivo": res_rec.operaciones,
                "tiempo_mediana_ms": round(t_ms, 6),
            }
        )
    df_recursivo = pd.DataFrame(filas_rec)
    df_recursivo.to_csv(DIR_DATOS / "exp1_pascal_recursivo.csv", index=False)

    print("[2/4] Ejecutando experimento de escalabilidad hasta n = 100,000...")
    valores_n = [
        10, 25, 50, 100, 200, 400, 600, 800, 1000,
        2500, 5000, 10000, 25000, 50000, 75000, 100000,
    ]
    filas_escala = []
    for n in valores_n:
        k = n // 2
        res_mult = formula_multiplicativa(n, k)
        ref_math = math.comb(n, k)
        assert res_mult.valor == ref_math

        t_mult = _medir_tiempo_ms(formula_multiplicativa, n, k, repeticiones=REPETICIONES)
        t_math = _medir_tiempo_ms(math.comb, n, k, repeticiones=REPETICIONES)

        val_sympy = int(sp.binomial(n, k)) if n <= 2500 else ref_math
        assert res_mult.valor == val_sympy

        if n <= 1000:
            res_memo = pascal_memorizacion(n, k)
            res_dp = pascal_dp_filas(n, k)
            assert res_memo.valor == ref_math == res_dp.valor
            ops_memo = res_memo.operaciones
            ops_dp = res_dp.operaciones
            t_memo = _medir_tiempo_ms(pascal_memorizacion, n, k, repeticiones=REPETICIONES)
            t_dp = _medir_tiempo_ms(pascal_dp_filas, n, k, repeticiones=REPETICIONES)
        else:
            ops_memo = np.nan
            ops_dp = np.nan
            t_memo = np.nan
            t_dp = np.nan

        filas_escala.append(
            {
                "n": n,
                "k": k,
                "teorico_nk": n * k,
                "teorico_mult": 2 * min(k, n - k),
                "ops_memo": ops_memo,
                "ops_dp": ops_dp,
                "ops_mult": res_mult.operaciones,
                "tiempo_memo_ms": round(t_memo, 6) if not np.isnan(t_memo) else np.nan,
                "tiempo_dp_ms": round(t_dp, 6) if not np.isnan(t_dp) else np.nan,
                "tiempo_mult_ms": round(t_mult, 6),
                "tiempo_math_comb_ms": round(t_math, 6),
            }
        )
    df_escala = pd.DataFrame(filas_escala)
    df_escala.to_csv(DIR_DATOS / "exp2_escalabilidad_metodos.csv", index=False)

    print("[3/4] Ejecutando experimento del Teorema de Lucas y regresión log-log...")
    p = 7
    filas_lucas = []
    for exp in range(1, 19):
        n = (10 ** exp) + 3
        teorico_pasos = _contar_digitos_base_p(n, p)
        # Elegimos k con dígitos k_i = floor(n_i / 2) <= n_i para evaluar el peor caso completo O(log_p n)
        k = sum((((n // (p ** i)) % p) // 2) * (p ** i) for i in range(teorico_pasos))
        res_luc = teorema_lucas(n, k, p)
        t_luc = _medir_tiempo_ms(teorema_lucas, n, k, p, repeticiones=REPETICIONES)
        assert res_luc.pasos == teorico_pasos
        filas_lucas.append(
            {
                "exponente_10": exp,
                "n": n,
                "k": k,
                "p": p,
                "valor_mod_p": res_luc.valor,
                "pasos_lucas": res_luc.pasos,
                "teorico_pasos": teorico_pasos,
                "operaciones_lucas": res_luc.operaciones,
                "tiempo_mediana_ms": round(t_luc, 6),
            }
        )
    df_lucas = pd.DataFrame(filas_lucas)
    df_lucas.to_csv(DIR_DATOS / "exp3_teorema_lucas.csv", index=False)

    sub_dp = df_escala[df_escala["n"] >= 50].dropna(subset=["ops_memo", "ops_dp"])
    regresiones = [
        _regresion_loglog(
            sub_dp["n"].to_numpy(),
            sub_dp["ops_memo"].to_numpy(),
            "Memorización (k = n/2 -> O(n^2))",
            esperado=2.0,
        ),
        _regresion_loglog(
            sub_dp["n"].to_numpy(),
            sub_dp["ops_dp"].to_numpy(),
            "PD por filas (k = n/2 -> O(n^2))",
            esperado=2.0,
        ),
        _regresion_loglog(
            df_escala["n"].to_numpy(),
            df_escala["ops_mult"].to_numpy(),
            "Fórmula multiplicativa (O(k))",
            esperado=1.0,
        ),
        _regresion_loglog(
            np.log(df_lucas["n"].to_numpy()) / math.log(p),
            df_lucas["pasos_lucas"].to_numpy(),
            "Teorema de Lucas vs log_p(n)",
            esperado=1.0,
        ),
    ]
    df_reg = pd.DataFrame(regresiones)
    df_reg.to_csv(DIR_DATOS / "resumen_regresion_loglog.csv", index=False)
    print("\n--- Resumen de regresión log-log (IC 95%) ---")
    print(df_reg.to_string(index=False))

    print("\n[4/4] Generando las 3 figuras oficiales a 300 dpi...")
    f1 = generar_figura_1_arbol_llamadas()
    f2 = generar_figura_2_triangulo_modulo()
    f3 = generar_figura_3_complejidad(df_recursivo, df_escala, df_lucas)
    print(f"Figuras guardadas en:\n - {f1}\n - {f2}\n - {f3}")


if __name__ == "__main__":
    ejecutar_todo()
import math
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from nucleo.binomial import (
    formula_multiplicativa,
    pascal_dp_filas,
    pascal_memorizacion,
    pascal_recursivo,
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
from nucleo.lucas import es_primo, teorema_lucas
from nucleo.polinomios import desarrollar_binomio, desarrollar_trinomio
from experimentos.ejecutar_experimentos import ejecutar_todo

st.set_page_config(
    page_title="Proyecto 7 - Coeficientes Binomiales",
    page_icon="📐",
    layout="wide",
)

st.title("Coeficientes Binomiales, Identidades y Teorema del Binomio")
st.caption("UNAJ · Ingeniería de Software y Sistemas · Estructuras Discretas I (2026-2)")

tabs = st.tabs(
    [
        "1. Cálculo C(n, k) y Conteo",
        "2. Teorema de Lucas",
        "3. Binomio y Trinomio",
        "4. Identidades Combinatorias",
        "5. Ecuaciones con Límites (PIE)",
        "6. Validación y Experimentos",
    ]
)

with tabs[0]:
    st.subheader("Cálculo de C(n, k) mediante cuatro algoritmos propios")
    col1, col2 = st.columns(2)
    with col1:
        n_val = st.number_input("Valor de n", min_value=0, max_value=10000, value=6, step=1)
    with col2:
        k_val = st.number_input("Valor de k", min_value=0, max_value=10000, value=3, step=1)

    if k_val > n_val:
        st.warning("Como k > n, por definición C(n, k) = 0.")

    filas = []
    if n_val <= 22:
        r_rec = pascal_recursivo(int(n_val), int(k_val))
        filas.append(
            {
                "Método": r_rec.metodo,
                "Resultado C(n, k)": str(r_rec.valor),
                "Llamadas": r_rec.llamadas,
                "Operaciones aritméticas": r_rec.operaciones,
                "Complejidad teórica": "O(2^n / √n)",
            }
        )
    else:
        filas.append(
            {
                "Método": "Recursión de Pascal",
                "Resultado C(n, k)": "Omitido (n > 22 evita explosión exponencial)",
                "Llamadas": None,
                "Operaciones aritméticas": None,
                "Complejidad teórica": "O(2^n / √n)",
            }
        )

    for fn, comp in [
        (pascal_memorizacion, "O(n·k)"),
        (pascal_dp_filas, "O(n·k)"),
        (formula_multiplicativa, "O(k)"),
    ]:
        if fn is pascal_memorizacion and n_val > 900:
            filas.append(
                {
                    "Método": "Memorización",
                    "Resultado C(n, k)": "Omitido (n > 900 por límite de pila)",
                    "Llamadas": None,
                    "Operaciones aritméticas": None,
                    "Complejidad teórica": comp,
                }
            )
            continue
        r = fn(int(n_val), int(k_val))
        filas.append(
            {
                "Método": r.metodo,
                "Resultado C(n, k)": str(r.valor),
                "Llamadas": r.llamadas,
                "Operaciones aritméticas": r.operaciones,
                "Complejidad teórica": comp,
            }
        )

    df_metodos = pd.DataFrame(filas)
    st.dataframe(df_metodos, use_container_width=True, hide_index=True)

    df_graf = df_metodos.dropna(subset=["Operaciones aritméticas"])
    if not df_graf.empty:
        fig = px.bar(
            df_graf,
            x="Método",
            y="Operaciones aritméticas",
            color="Método",
            text="Operaciones aritméticas",
            title=f"Comparación de operaciones elementales para C({n_val}, {k_val})",
        )
        st.plotly_chart(fig, use_container_width=True)

with tabs[1]:
    st.subheader("Cálculo modular C(n, k) mod p para n grande")
    c1, c2, c3 = st.columns(3)
    with c1:
        n_luc = st.number_input("n (puede ser muy grande)", min_value=0, value=100000, step=1)
    with c2:
        k_luc = st.number_input("k", min_value=0, value=45678, step=1)
    with c3:
        p_luc = st.number_input("Primo p", min_value=2, value=13, step=1)

    if not es_primo(int(p_luc)):
        st.error(f"El número {p_luc} no es primo. El Teorema de Lucas requiere p primo.")
    else:
        res_l = teorema_lucas(int(n_luc), int(k_luc), int(p_luc))
        m1, m2, m3 = st.columns(3)
        m1.metric(f"C({n_luc}, {k_luc}) mod {p_luc}", res_l.valor)
        m2.metric("Pasos en base p", res_l.pasos)
        m3.metric("Cota teórica ⌊log_p(n)⌋ + 1", math.floor(math.log(max(1, n_luc), p_luc)) + 1)

        if res_l.descomposicion:
            df_desc = pd.DataFrame(
                res_l.descomposicion,
                columns=["Posición i", f"Dígito n_i (base {p_luc})", f"Dígito k_i (base {p_luc})", f"C(n_i, k_i) mod {p_luc}"],
            )
            st.dataframe(df_desc, use_container_width=True, hide_index=True)

with tabs[2]:
    st.subheader("Desarrollo del Teorema del Binomio y Multinomial")
    modo = st.radio("Expresión a desarrollar", ["Binomio (a + b)^n", "Trinomio (x + y + z)^n"], horizontal=True)
    n_pol = st.slider("Exponente n", min_value=0, max_value=12, value=4)

    if modo.startswith("Binomio"):
        res_p = desarrollar_binomio(n_pol)
        st.latex(res_p["latex"])
        st.info(f"Términos generados: {res_p['numero_terminos']} (n + 1) | Suma de coeficientes: {res_p['suma_coeficientes']} (2^n)")
        st.dataframe(pd.DataFrame(res_p["terminos"]), use_container_width=True, hide_index=True)
    else:
        res_t = desarrollar_trinomio(n_pol)
        st.latex(res_t["latex"])
        st.info(f"Términos generados: {res_t['numero_terminos']} = C(n+2, 2) | Suma de coeficientes: {res_t['suma_coeficientes']} (3^n)")
        st.dataframe(pd.DataFrame(res_t["terminos"]), use_container_width=True, hide_index=True)

with tabs[3]:
    st.subheader("Verificación automática de identidades combinatorias")
    col_a, col_b, col_c, col_d = st.columns(4)
    id_n = col_a.number_input("n", min_value=1, max_value=60, value=8)
    id_k = col_b.number_input("k", min_value=1, max_value=int(id_n) - 1 if id_n > 1 else 1, value=min(3, max(1, int(id_n) - 1)))
    id_m = col_c.number_input("m (Vandermonde)", min_value=0, max_value=60, value=5)
    id_r = col_d.number_input("r (Vandermonde)", min_value=0, max_value=int(id_m + id_n), value=4)

    lista_id = [
        verificar_simetria(int(id_n), int(id_k)),
        verificar_pascal(int(id_n), int(id_k)),
        verificar_suma_fila(int(id_n)),
        verificar_vandermonde(int(id_m), int(id_n), int(id_r)),
        verificar_palo_hockey(int(id_n), int(id_k)),
    ]
    for item in lista_id:
        with st.expander(f"{'✅' if item['cumple'] else '❌'} {item['nombre']} ({item['parametros']})", expanded=True):
            st.latex(item["formula_latex"])
            st.write(item["detalle"])

with tabs[4]:
    st.subheader("Soluciones enteras de x₁ + x₂ + ... + xₖ = n con límites")
    c_k, c_n = st.columns(2)
    num_vars = c_k.slider("Número de variables (k)", min_value=2, max_value=6, value=3)
    suma_obj = c_n.number_input("Suma objetivo (n)", min_value=0, max_value=60, value=10)

    limites = []
    cols_lim = st.columns(num_vars)
    for idx in range(num_vars):
        with cols_lim[idx]:
            st.markdown(f"**Variable $x_{{{idx + 1}}}$**")
            li = st.number_input(f"l_{idx + 1}", min_value=0, max_value=30, value=1 if idx == 0 else 0, key=f"l_{idx}")
            ui = st.number_input(f"u_{idx + 1}", min_value=int(li), max_value=40, value=max(int(li), 4 + idx), key=f"u_{idx}")
            limites.append((int(li), int(ui)))

    res_pie = contar_soluciones_pie(int(suma_obj), limites)
    res_enum = enumerar_soluciones_acotadas(int(suma_obj), limites)

    m_a, m_b, m_c = st.columns(3)
    m_a.metric("Conteo exacto (Inclusión-Exclusión)", res_pie.total_soluciones)
    m_b.metric("Conteo por enumeración directa", res_enum.total_soluciones)
    m_c.metric("Coincidencia", "Exacta (100%)" if res_pie.total_soluciones == res_enum.total_soluciones else "Error")

    if res_pie.terminos_pie:
        st.markdown("**Desglose de términos del Principio de Inclusión-Exclusión:**")
        st.dataframe(pd.DataFrame(res_pie.terminos_pie), use_container_width=True, hide_index=True)

    if res_enum.soluciones:
        st.markdown(f"**Soluciones encontradas ({len(res_enum.soluciones)} mostradas):**")
        df_sol = pd.DataFrame(res_enum.soluciones, columns=[f"x_{i + 1}" for i in range(num_vars)])
        st.dataframe(df_sol, use_container_width=True, hide_index=True)

with tabs[5]:
    st.subheader("Validación mínima y resultados experimentales")
    r_val = pascal_recursivo(6, 3)
    st.success(f"Caso de validación mínima C(6, 3): valor = {r_val.valor}, llamadas recursivas = {r_val.llamadas} (2·20 - 1 = 39).")

    if st.button("Ejecutar experimentos y regenerar CSV + figuras (300 dpi)"):
        with st.spinner("Ejecutando pruebas con 30 repeticiones y generando gráficos..."):
            ejecutar_todo()
        st.success("Experimentos completados y figuras actualizadas.")

    ruta_reg = Path("datos/resumen_regresion_loglog.csv")
    if ruta_reg.exists():
        st.markdown("**Regresión log-log de complejidad (IC 95%):**")
        st.dataframe(pd.read_csv(ruta_reg), use_container_width=True, hide_index=True)

    for titulo_fig, nombre_png in [
        ("Figura 1: Árbol de llamadas de C(6, 3)", "fig1_arbol_llamadas_C6_3.png"),
        ("Figura 2: Triángulo de Pascal módulo 2, 3 y 5", "fig2_triangulo_pascal_modulo.png"),
        ("Figura 3: Operaciones contadas frente a curvas teóricas", "fig3_complejidad_operaciones.png"),
    ]:
        ruta_img = Path("experimentos/figuras") / nombre_png
        if ruta_img.exists():
            st.markdown(f"**{titulo_fig}**")
            st.image(str(ruta_img), use_container_width=True)

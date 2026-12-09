from .binomial import formula_multiplicativa


def _formatear_factor(simbolo: str, exponente: int, latex: bool = False) -> str:
    if exponente == 0:
        return ""
    if exponente == 1:
        return simbolo
    return f"{simbolo}^{{{exponente}}}" if latex else f"{simbolo}^{exponente}"


def desarrollar_binomio(n: int, sim_a: str = "a", sim_b: str = "b") -> dict:
    """
    Desarrolla (a + b)^n = sum_{k=0}^n C(n, k) * a^(n-k) * b^k.
    """
    if not isinstance(n, int) or n < 0:
        raise ValueError("n debe ser un entero no negativo.")

    terminos = []
    partes_texto = []
    partes_latex = []

    for k in range(n + 1):
        coef = formula_multiplicativa(n, k).valor
        exp_a = n - k
        exp_b = k
        terminos.append({"k": k, "coef": coef, "exp_a": exp_a, "exp_b": exp_b})

        var_txt = _formatear_factor(sim_a, exp_a, False) + _formatear_factor(sim_b, exp_b, False)
        var_tex = _formatear_factor(sim_a, exp_a, True) + _formatear_factor(sim_b, exp_b, True)

        if not var_txt:
            partes_texto.append(str(coef))
            partes_latex.append(str(coef))
        elif coef == 1:
            partes_texto.append(var_txt)
            partes_latex.append(var_tex)
        else:
            partes_texto.append(f"{coef}{var_txt}")
            partes_latex.append(f"{coef}{var_tex}")

    return {
        "n": n,
        "terminos": terminos,
        "numero_terminos": len(terminos),
        "suma_coeficientes": sum(t["coef"] for t in terminos),
        "texto": " + ".join(partes_texto),
        "latex": f"({sim_a} + {sim_b})^{{{n}}} = " + " + ".join(partes_latex),
    }


def coeficiente_multinomial(n: int, ks: tuple[int, ...]) -> int:
    """
    Calcula el coeficiente multinomial n! / (k1! * k2! * ... * km!)
    como producto de coeficientes binomiales sucesivos.
    """
    if sum(ks) != n or any(ki < 0 for ki in ks):
        raise ValueError("Los exponentes deben ser no negativos y sumar n.")

    resultado = 1
    restante = n
    for ki in ks:
        resultado *= formula_multiplicativa(restante, ki).valor
        restante -= ki
    return resultado


def desarrollar_trinomio(
    n: int, sim_x: str = "x", sim_y: str = "y", sim_z: str = "z"
) -> dict:
    """
    Desarrolla (x + y + z)^n mediante coeficientes multinomiales.
    """
    if not isinstance(n, int) or n < 0:
        raise ValueError("n debe ser un entero no negativo.")

    terminos = []
    partes_texto = []
    partes_latex = []

    for i in range(n, -1, -1):
        for j in range(n - i, -1, -1):
            k = n - i - j
            coef = coeficiente_multinomial(n, (i, j, k))
            terminos.append({"i": i, "j": j, "k": k, "coef": coef})

            var_txt = (
                _formatear_factor(sim_x, i, False)
                + _formatear_factor(sim_y, j, False)
                + _formatear_factor(sim_z, k, False)
            )
            var_tex = (
                _formatear_factor(sim_x, i, True)
                + _formatear_factor(sim_y, j, True)
                + _formatear_factor(sim_z, k, True)
            )

            if not var_txt:
                partes_texto.append(str(coef))
                partes_latex.append(str(coef))
            elif coef == 1:
                partes_texto.append(var_txt)
                partes_latex.append(var_tex)
            else:
                partes_texto.append(f"{coef}{var_txt}")
                partes_latex.append(f"{coef}{var_tex}")

    return {
        "n": n,
        "terminos": terminos,
        "numero_terminos": len(terminos),
        "suma_coeficientes": sum(t["coef"] for t in terminos),
        "texto": " + ".join(partes_texto),
        "latex": f"({sim_x} + {sim_y} + {sim_z})^{{{n}}} = " + " + ".join(partes_latex),
    }

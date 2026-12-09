from dataclasses import dataclass
from .binomial import formula_multiplicativa


@dataclass
class ResultadoPIE:
    total_soluciones: int
    n_reducido: int
    terminos_pie: list[dict]


@dataclass
class ResultadoEnumeracion:
    total_soluciones: int
    soluciones: list[tuple[int, ...]]
    truncado: bool


def contar_soluciones_pie(n: int, limites: list[tuple[int, int]]) -> ResultadoPIE:
    """
    Cuenta soluciones enteras de x_1 + ... + x_k = n con l_i <= x_i <= u_i
    mediante el Principio de Inclusión-Exclusión (PIE).
    """
    if not limites:
        raise ValueError("Debe existir al menos una variable.")

    k = len(limites)
    capacidades: list[int] = []
    suma_inferiores = 0
    suma_superiores = 0

    for idx, (li, ui) in enumerate(limites, start=1):
        if li > ui:
            raise ValueError(f"En x_{idx}, el límite inferior ({li}) supera al superior ({ui}).")
        suma_inferiores += li
        suma_superiores += ui
        capacidades.append(ui - li)

    n_reducido = n - suma_inferiores
    if n < suma_inferiores or n > suma_superiores:
        return ResultadoPIE(total_soluciones=0, n_reducido=n_reducido, terminos_pie=[])

    total = 0
    terminos_pie: list[dict] = []

    for mascara in range(1 << k):
        subconjunto = []
        exceso = 0
        for i in range(k):
            if (mascara >> i) & 1:
                subconjunto.append(f"x_{i + 1}")
                exceso += capacidades[i] + 1

        tam_s = len(subconjunto)
        signo = -1 if (tam_s % 2 == 1) else 1
        n_restante = n_reducido - exceso

        if n_restante >= 0:
            comb = formula_multiplicativa(n_restante + k - 1, k - 1).valor
            aporte = signo * comb
            total += aporte
        else:
            comb = 0
            aporte = 0

        terminos_pie.append(
            {
                "subconjunto": "{" + ", ".join(subconjunto) + "}" if subconjunto else "∅",
                "cardinalidad": tam_s,
                "signo": "+" if signo > 0 else "-",
                "combinacion": f"C({n_restante + k - 1}, {k - 1})" if n_restante >= 0 else "0",
                "aporte": aporte,
            }
        )

    return ResultadoPIE(
        total_soluciones=total,
        n_reducido=n_reducido,
        terminos_pie=terminos_pie,
    )


def enumerar_soluciones_acotadas(
    n: int, limites: list[tuple[int, int]], max_guardar: int = 5000
) -> ResultadoEnumeracion:
    """
    Enumera explícitamente las soluciones enteras de x_1 + ... + x_k = n con l_i <= x_i <= u_i
    mediante backtracking con poda de cotas (sin itertools), para contrastar con PIE.
    """
    if not limites:
        raise ValueError("Debe existir al menos una variable.")

    k = len(limites)
    for idx, (li, ui) in enumerate(limites, start=1):
        if li > ui:
            raise ValueError(f"En x_{idx}, el límite inferior ({li}) supera al superior ({ui}).")

    min_sufijo = [0] * (k + 1)
    max_sufijo = [0] * (k + 1)
    for i in range(k - 1, -1, -1):
        min_sufijo[i] = min_sufijo[i + 1] + limites[i][0]
        max_sufijo[i] = max_sufijo[i + 1] + limites[i][1]

    soluciones: list[tuple[int, ...]] = []
    actual: list[int] = []
    total = 0

    def _backtrack(idx: int, suma_actual: int) -> None:
        nonlocal total
        if idx == k:
            if suma_actual == n:
                total += 1
                if len(soluciones) < max_guardar:
                    soluciones.append(tuple(actual))
            return

        li, ui = limites[idx]
        val_min = max(li, n - suma_actual - max_sufijo[idx + 1])
        val_max = min(ui, n - suma_actual - min_sufijo[idx + 1])

        for val in range(val_min, val_max + 1):
            actual.append(val)
            _backtrack(idx + 1, suma_actual + val)
            actual.pop()

    _backtrack(0, 0)
    return ResultadoEnumeracion(
        total_soluciones=total,
        soluciones=soluciones,
        truncado=total > max_guardar,
    )

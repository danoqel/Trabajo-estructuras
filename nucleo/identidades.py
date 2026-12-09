from .binomial import formula_multiplicativa


def _c(n: int, k: int) -> int:
    return formula_multiplicativa(n, k).valor


def verificar_simetria(n: int, k: int) -> dict:
    if not (0 <= k <= n):
        raise ValueError("Se requiere 0 <= k <= n.")
    izq = _c(n, k)
    der = _c(n, n - k)
    return {
        "nombre": "Simetría",
        "formula_latex": r"\binom{n}{k} = \binom{n}{n-k}",
        "parametros": f"n={n}, k={k}",
        "lado_izquierdo": izq,
        "lado_derecho": der,
        "cumple": izq == der,
        "detalle": f"C({n}, {k}) = {izq}  |  C({n}, {n - k}) = {der}",
    }


def verificar_pascal(n: int, k: int) -> dict:
    if not (1 <= k <= n - 1):
        raise ValueError("Se requiere 1 <= k <= n - 1.")
    izq = _c(n, k)
    c1 = _c(n - 1, k - 1)
    c2 = _c(n - 1, k)
    der = c1 + c2
    return {
        "nombre": "Regla de Pascal",
        "formula_latex": r"\binom{n}{k} = \binom{n-1}{k-1} + \binom{n-1}{k}",
        "parametros": f"n={n}, k={k}",
        "lado_izquierdo": izq,
        "lado_derecho": der,
        "cumple": izq == der,
        "detalle": f"C({n}, {k}) = {izq}  |  C({n-1}, {k-1}) + C({n-1}, {k}) = {c1} + {c2} = {der}",
    }


def verificar_suma_fila(n: int) -> dict:
    if n < 0:
        raise ValueError("Se requiere n >= 0.")
    valores = [_c(n, k) for k in range(n + 1)]
    izq = sum(valores)
    der = 1 << n
    return {
        "nombre": "Suma de fila (2^n)",
        "formula_latex": r"\sum_{k=0}^{n} \binom{n}{k} = 2^n",
        "parametros": f"n={n}",
        "lado_izquierdo": izq,
        "lado_derecho": der,
        "cumple": izq == der,
        "detalle": f"Suma = {' + '.join(map(str, valores))} = {izq}  |  2^{n} = {der}",
    }


def verificar_vandermonde(m: int, n: int, r: int) -> dict:
    if m < 0 or n < 0 or not (0 <= r <= m + n):
        raise ValueError("Se requiere m >= 0, n >= 0 y 0 <= r <= m + n.")
    izq = sum(_c(m, j) * _c(n, r - j) for j in range(r + 1))
    der = _c(m + n, r)
    return {
        "nombre": "Identidad de Vandermonde",
        "formula_latex": r"\sum_{j=0}^{r} \binom{m}{j}\binom{n}{r-j} = \binom{m+n}{r}",
        "parametros": f"m={m}, n={n}, r={r}",
        "lado_izquierdo": izq,
        "lado_derecho": der,
        "cumple": izq == der,
        "detalle": f"Suma productos = {izq}  |  C({m + n}, {r}) = {der}",
    }


def verificar_palo_hockey(n: int, r: int) -> dict:
    if not (0 <= r <= n):
        raise ValueError("Se requiere 0 <= r <= n.")
    izq = sum(_c(i, r) for i in range(r, n + 1))
    der = _c(n + 1, r + 1)
    return {
        "nombre": "Identidad del palo de hockey",
        "formula_latex": r"\sum_{i=r}^{n} \binom{i}{r} = \binom{n+1}{r+1}",
        "parametros": f"n={n}, r={r}",
        "lado_izquierdo": izq,
        "lado_derecho": der,
        "cumple": izq == der,
        "detalle": f"Suma diagonal = {izq}  |  C({n + 1}, {r + 1}) = {der}",
    }


def verificar_todas_identidades(n: int = 8, k: int = 3, m: int = 5, r: int = 4) -> list[dict]:
    return [
        verificar_simetria(n, k),
        verificar_pascal(n, k),
        verificar_suma_fila(n),
        verificar_vandermonde(m, n, r),
        verificar_palo_hockey(n, k),
    ]

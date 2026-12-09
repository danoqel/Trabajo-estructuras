from dataclasses import dataclass, field
import sys


@dataclass
class ResultadoBinomial:
    valor: int
    llamadas: int
    operaciones: int
    metodo: str


@dataclass
class NodoLlamada:
    id_nodo: int
    n: int
    k: int
    valor: int
    es_repetido: bool
    hijos: list["NodoLlamada"] = field(default_factory=list)


def _validar_n(n: int) -> None:
    if not isinstance(n, int) or n < 0:
        raise ValueError("n debe ser un entero mayor o igual a 0.")


def pascal_recursivo(n: int, k: int) -> ResultadoBinomial:
    """
    Calcula C(n, k) por recursión directa de Pascal.
    Realiza exactamente 2*C(n, k) - 1 llamadas para 0 <= k <= n.
    """
    _validar_n(n)
    if k < 0 or k > n:
        return ResultadoBinomial(valor=0, llamadas=1, operaciones=1, metodo="Recursión de Pascal")

    llamadas = 0
    operaciones = 0

    def _rec(ni: int, ki: int) -> int:
        nonlocal llamadas, operaciones
        llamadas += 1
        if ki == 0 or ki == ni:
            return 1
        operaciones += 1
        return _rec(ni - 1, ki - 1) + _rec(ni - 1, ki)

    valor = _rec(n, k)
    return ResultadoBinomial(
        valor=valor,
        llamadas=llamadas,
        operaciones=operaciones,
        metodo="Recursión de Pascal",
    )


def pascal_memorizacion(n: int, k: int) -> ResultadoBinomial:
    """
    Calcula C(n, k) con programación dinámica top-down (memorización).
    Costo temporal y espacial: O(n * k).
    """
    _validar_n(n)
    if k < 0 or k > n:
        return ResultadoBinomial(valor=0, llamadas=1, operaciones=1, metodo="Memorización")

    memo: dict[tuple[int, int], int] = {}
    llamadas = 0
    operaciones = 0

    def _rec(ni: int, ki: int) -> int:
        nonlocal llamadas, operaciones
        llamadas += 1
        estado = (ni, ki)
        if estado in memo:
            return memo[estado]
        if ki == 0 or ki == ni:
            memo[estado] = 1
            return 1
        operaciones += 1
        res = _rec(ni - 1, ki - 1) + _rec(ni - 1, ki)
        memo[estado] = res
        return res

    limite_anterior = sys.getrecursionlimit()
    if n + 100 > limite_anterior:
        sys.setrecursionlimit(n + 100)
    try:
        valor = _rec(n, k)
    finally:
        sys.setrecursionlimit(limite_anterior)

    return ResultadoBinomial(
        valor=valor,
        llamadas=llamadas,
        operaciones=operaciones,
        metodo="Memorización",
    )


def pascal_dp_filas(n: int, k: int) -> ResultadoBinomial:
    """
    Calcula C(n, k) mediante programación dinámica bottom-up por filas en 1D.
    Costo temporal: O(n * k).
    """
    _validar_n(n)
    if k < 0 or k > n:
        return ResultadoBinomial(valor=0, llamadas=0, operaciones=1, metodo="PD por filas")

    fila = [0] * (k + 1)
    fila[0] = 1
    operaciones = 0

    for i in range(1, n + 1):
        limite = min(i, k)
        for j in range(limite, 0, -1):
            fila[j] = fila[j] + fila[j - 1]
            operaciones += 1

    return ResultadoBinomial(
        valor=fila[k],
        llamadas=0,
        operaciones=operaciones,
        metodo="PD por filas",
    )


def formula_multiplicativa(n: int, k: int) -> ResultadoBinomial:
    """
    Calcula C(n, k) mediante el producto iterativo exacto aprovechando simetría.
    Costo temporal: O(min(k, n - k)) = O(k).
    """
    _validar_n(n)
    if k < 0 or k > n:
        return ResultadoBinomial(valor=0, llamadas=0, operaciones=1, metodo="Fórmula multiplicativa")

    k_eff = min(k, n - k)
    resultado = 1
    operaciones = 0

    for i in range(1, k_eff + 1):
        resultado = (resultado * (n - i + 1)) // i
        operaciones += 2

    return ResultadoBinomial(
        valor=resultado,
        llamadas=0,
        operaciones=operaciones,
        metodo="Fórmula multiplicativa",
    )


def construir_arbol_llamadas(n: int, k: int) -> tuple[NodoLlamada, int, int]:
    """
    Construye el árbol completo de llamadas recursivas de C(n, k),
    marcando los subproblemas que se recalculan más de una vez.
    Retorna: (nodo_raiz, total_llamadas, total_repetidas).
    """
    _validar_n(n)
    if k < 0 or k > n:
        raise ValueError("Se requiere 0 <= k <= n para construir el árbol.")

    vistos: set[tuple[int, int]] = set()
    contador_id = 0
    total_repetidas = 0

    def _construir(ni: int, ki: int) -> NodoLlamada:
        nonlocal contador_id, total_repetidas
        id_actual = contador_id
        contador_id += 1

        estado = (ni, ki)
        repetido = estado in vistos
        if repetido:
            total_repetidas += 1
        else:
            vistos.add(estado)

        if ki == 0 or ki == ni:
            return NodoLlamada(id_nodo=id_actual, n=ni, k=ki, valor=1, es_repetido=repetido)

        izq = _construir(ni - 1, ki - 1)
        der = _construir(ni - 1, ki)
        return NodoLlamada(
            id_nodo=id_actual,
            n=ni,
            k=ki,
            valor=izq.valor + der.valor,
            es_repetido=repetido,
            hijos=[izq, der],
        )

    raiz = _construir(n, k)
    return raiz, contador_id, total_repetidas


def generar_triangulo_pascal_mod(filas: int, modulo: int) -> list[list[int]]:
    """
    Genera las primeras 'filas' (0 .. filas-1) del triángulo de Pascal módulo 'modulo'.
    """
    if filas <= 0 or modulo < 2:
        raise ValueError("filas debe ser >= 1 y modulo >= 2.")

    triangulo: list[list[int]] = []
    for n in range(filas):
        fila = [1] * (n + 1)
        for k in range(1, n):
            fila[k] = (triangulo[n - 1][k - 1] + triangulo[n - 1][k]) % modulo
        triangulo.append(fila)
    return triangulo
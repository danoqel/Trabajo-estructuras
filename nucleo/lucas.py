from dataclasses import dataclass
from .binomial import formula_multiplicativa


@dataclass
class ResultadoLucas:
    valor: int
    pasos: int
    operaciones: int
    descomposicion: list[tuple[int, int, int, int]]


def es_primo(p: int) -> bool:
    if not isinstance(p, int) or p < 2:
        return False
    if p in (2, 3):
        return True
    if p % 2 == 0 or p % 3 == 0:
        return False
    i = 5
    while i * i <= p:
        if p % i == 0 or p % (i + 2) == 0:
            return False
        i += 6
    return True


def descomponer_base_p(numero: int, p: int) -> list[int]:
    if numero == 0:
        return [0]
    digitos: list[int] = []
    actual = numero
    while actual > 0:
        digitos.append(actual % p)
        actual //= p
    return digitos


def teorema_lucas(n: int, k: int, p: int) -> ResultadoLucas:
    """
    Calcula C(n, k) mod p mediante el Teorema de Lucas en O(log_p n) pasos.
    """
    if not isinstance(n, int) or n < 0:
        raise ValueError("n debe ser un entero no negativo.")
    if not es_primo(p):
        raise ValueError(f"p={p} debe ser un número primo.")
    if k < 0 or k > n:
        return ResultadoLucas(valor=0, pasos=1, operaciones=1, descomposicion=[])

    digitos_n = descomponer_base_p(n, p)
    digitos_k = descomponer_base_p(k, p)

    longitud = len(digitos_n)
    while len(digitos_k) < longitud:
        digitos_k.append(0)

    resultado = 1
    pasos = 0
    operaciones = 0
    descomposicion: list[tuple[int, int, int, int]] = []

    for i in range(longitud):
        pasos += 1
        ni = digitos_n[i]
        ki = digitos_k[i]
        if ki > ni:
            descomposicion.append((i, ni, ki, 0))
            return ResultadoLucas(
                valor=0,
                pasos=pasos,
                operaciones=operaciones + 1,
                descomposicion=descomposicion,
            )
        res_local = formula_multiplicativa(ni, ki)
        c_i = res_local.valor % p
        operaciones += res_local.operaciones + 2
        resultado = (resultado * c_i) % p
        descomposicion.append((i, ni, ki, c_i))

    return ResultadoLucas(
        valor=resultado,
        pasos=pasos,
        operaciones=operaciones,
        descomposicion=descomposicion,
    )

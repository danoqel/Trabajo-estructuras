from .binomial import (
    ResultadoBinomial,
    NodoLlamada,
    pascal_recursivo,
    pascal_memorizacion,
    pascal_dp_filas,
    formula_multiplicativa,
    construir_arbol_llamadas,
    generar_triangulo_pascal_mod,
)
from .lucas import ResultadoLucas, es_primo, teorema_lucas
from .polinomios import (
    desarrollar_binomio,
    coeficiente_multinomial,
    desarrollar_trinomio,
)
from .identidades import (
    verificar_simetria,
    verificar_pascal,
    verificar_suma_fila,
    verificar_vandermonde,
    verificar_palo_hockey,
    verificar_todas_identidades,
)
from .inclusion_exclusion import (
    ResultadoPIE,
    ResultadoEnumeracion,
    contar_soluciones_pie,
    enumerar_soluciones_acotadas,
)

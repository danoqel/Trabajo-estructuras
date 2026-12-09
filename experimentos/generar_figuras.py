from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

from nucleo.binomial import (
    NodoLlamada,
    construir_arbol_llamadas,
    generar_triangulo_pascal_mod,
)

DIR_FIGURAS = Path(__file__).resolve().parent / "figuras"


def generar_figura_1_arbol_llamadas(ruta_salida: Path | None = None) -> Path:
    """
    Figura 1: Árbol de llamadas de C(6, 3) con los 39 nodos y los subproblemas
    repetidos coloreados (15 cálculos nuevos vs. 24 recálculos redundantes).
    """
    DIR_FIGURAS.mkdir(parents=True, exist_ok=True)
    destino = ruta_salida or (DIR_FIGURAS / "fig1_arbol_llamadas_C6_3.png")

    raiz, total_llamadas, total_repetidas = construir_arbol_llamadas(6, 3)
    posiciones: dict[int, tuple[float, float]] = {}
    hoja_idx = 0

    def _asignar_pos(nodo: NodoLlamada, profundidad: int) -> float:
        nonlocal hoja_idx
        if not nodo.hijos:
            x = float(hoja_idx)
            hoja_idx += 1
        else:
            xs = [_asignar_pos(h, profundidad + 1) for h in nodo.hijos]
            x = sum(xs) / len(xs)
        posiciones[nodo.id_nodo] = (x, -float(profundidad))
        return x

    _asignar_pos(raiz, 0)

    fig, ax = plt.subplots(figsize=(15.5, 7.5), dpi=300)

    def _dibujar_aristas(nodo: NodoLlamada) -> None:
        x0, y0 = posiciones[nodo.id_nodo]
        for hijo in nodo.hijos:
            x1, y1 = posiciones[hijo.id_nodo]
            ax.plot([x0, x1], [y0, y1], color="#64748B", linewidth=1.1, zorder=1)
            _dibujar_aristas(hijo)

    def _dibujar_nodos(nodo: NodoLlamada) -> None:
        x, y = posiciones[nodo.id_nodo]
        color_fondo = "#FCA5A5" if nodo.es_repetido else "#93C5FD"
        color_borde = "#B91C1C" if nodo.es_repetido else "#1D4ED8"
        ax.scatter(
            [x],
            [y],
            s=620,
            color=color_fondo,
            edgecolors=color_borde,
            linewidths=1.4,
            zorder=3,
        )
        ax.text(
            x,
            y,
            f"({nodo.n},{nodo.k})",
            ha="center",
            va="center",
            fontsize=7.5,
            fontweight="bold",
            color="#0F172A",
            zorder=4,
        )
        for hijo in nodo.hijos:
            _dibujar_nodos(hijo)

    _dibujar_aristas(raiz)
    _dibujar_nodos(raiz)

    parche_unico = mpatches.Patch(
        facecolor="#93C5FD",
        edgecolor="#1D4ED8",
        label=f"Primera evaluación ({total_llamadas - total_repetidas} estados únicos)",
    )
    parche_rep = mpatches.Patch(
        facecolor="#FCA5A5",
        edgecolor="#B91C1C",
        label=f"Subproblema repetido ({total_repetidas} llamadas redundantes)",
    )
    ax.legend(handles=[parche_unico, parche_rep], loc="lower left", frameon=True, fontsize=10)
    ax.set_title(
        f"Árbol de llamadas recursivas de C(6, 3) = 20  |  Total: {total_llamadas} llamadas (2·C(6,3) - 1)",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    ax.axis("off")
    plt.tight_layout()
    fig.savefig(destino, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return destino


def generar_figura_2_triangulo_modulo(ruta_salida: Path | None = None, filas: int = 64) -> Path:
    """
    Figura 2: Triángulo de Pascal módulo 2, 3 y 5 (patrón fractal de Sierpinski).
    """
    DIR_FIGURAS.mkdir(parents=True, exist_ok=True)
    destino = ruta_salida or (DIR_FIGURAS / "fig2_triangulo_pascal_modulo.png")

    modulos = [2, 3, 5]
    paletas = ["Blues", "viridis", "plasma"]

    fig, axes = plt.subplots(1, 3, figsize=(15, 5.2), dpi=300)

    for ax, mod, cmap in zip(axes, modulos, paletas):
        triangulo = generar_triangulo_pascal_mod(filas, mod)
        matriz = np.full((filas, 2 * filas - 1), np.nan)
        centro = filas - 1
        for n, fila in enumerate(triangulo):
            inicio = centro - n
            for k, val in enumerate(fila):
                matriz[n, inicio + 2 * k] = val

        im = ax.imshow(matriz, cmap=cmap, aspect="auto", interpolation="nearest")
        ax.set_title(f"Triángulo de Pascal mod {mod}", fontsize=12, fontweight="bold")
        ax.set_xlabel("Posición centrada", fontsize=10)
        if mod == 2:
            ax.set_ylabel("Fila n (0 a 63)", fontsize=10)
        cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, ticks=list(range(mod)))
        cbar.set_label(f"Residuo mod {mod}", fontsize=9)

    fig.suptitle(
        "Estructura autosimilar (patrón de Sierpinski) en C(n, k) mod p",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    fig.savefig(destino, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return destino


def generar_figura_3_complejidad(
    df_recursivo: pd.DataFrame,
    df_escala: pd.DataFrame,
    df_lucas: pd.DataFrame,
    ruta_salida: Path | None = None,
) -> Path:
    """
    Figura 3: Operaciones contadas frente a n con la curva teórica superpuesta
    para los 4 métodos y el Teorema de Lucas.
    """
    DIR_FIGURAS.mkdir(parents=True, exist_ok=True)
    destino = ruta_salida or (DIR_FIGURAS / "fig3_complejidad_operaciones.png")

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), dpi=300)

    ax1 = axes[0, 0]
    ax1.plot(
        df_recursivo["n"],
        df_recursivo["teorico_llamadas"],
        "--",
        color="#DC2626",
        linewidth=2.0,
        label="Teórico: 2·C(n, ⌊n/2⌋) - 1",
    )
    ax1.scatter(
        df_recursivo["n"],
        df_recursivo["llamadas_recursivo"],
        color="#1D4ED8",
        s=36,
        zorder=3,
        label="Llamadas medidas",
    )
    ax1.set_yscale("log")
    ax1.set_title("A) Recursión de Pascal: O(2^n / √n)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("n (con k = ⌊n/2⌋)")
    ax1.set_ylabel("Número de llamadas (escala log)")
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=9)

    ax2 = axes[0, 1]
    sub_dp = df_escala[df_escala["n"] <= 1000]
    ax2.plot(
        sub_dp["n"],
        sub_dp["teorico_nk"],
        "--",
        color="#111827",
        linewidth=1.8,
        label="Cota teórica: n · k",
    )
    ax2.plot(
        sub_dp["n"],
        sub_dp["ops_dp"],
        color="#059669",
        linewidth=2.0,
        label="PD por filas (operaciones)",
    )
    ax2.plot(
        sub_dp["n"],
        sub_dp["ops_memo"],
        color="#D97706",
        linewidth=2.0,
        label="Memorización (operaciones)",
    )
    ax2.set_title("B) Memorización y PD por filas: O(n·k)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("n (con k = ⌊n/2⌋)")
    ax2.set_ylabel("Operaciones elementales")
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=9)

    ax3 = axes[1, 0]
    ax3.plot(
        df_escala["n"],
        df_escala["teorico_mult"],
        "--",
        color="#DC2626",
        linewidth=2.0,
        label="Teórico: 2·min(k, n-k) = O(k)",
    )
    ax3.scatter(
        df_escala["n"],
        df_escala["ops_mult"],
        color="#7C3AED",
        s=28,
        zorder=3,
        label="Operaciones medidas",
    )
    ax3.set_title("C) Fórmula multiplicativa: O(k)", fontsize=11, fontweight="bold")
    ax3.set_xlabel("n (hasta 10⁵, con k = ⌊n/2⌋)")
    ax3.set_ylabel("Operaciones elementales")
    ax3.grid(True, alpha=0.3)
    ax3.legend(fontsize=9)

    ax4 = axes[1, 1]
    ax4.plot(
        df_lucas["n"],
        df_lucas["teorico_pasos"],
        "--",
        color="#DC2626",
        linewidth=2.0,
        label="Teórico: ⌊log_p(n)⌋ + 1 (p = 7)",
    )
    ax4.scatter(
        df_lucas["n"],
        df_lucas["pasos_lucas"],
        color="#0284C7",
        s=32,
        zorder=3,
        label="Pasos medidos",
    )
    ax4.set_xscale("log")
    ax4.set_title("D) Teorema de Lucas: O(log_p n)", fontsize=11, fontweight="bold")
    ax4.set_xlabel("n (escala logarítmica, hasta 10¹⁸)")
    ax4.set_ylabel("Pasos en base p")
    ax4.grid(True, alpha=0.3)
    ax4.legend(fontsize=9)

    fig.suptitle(
        "Conteo experimental de operaciones frente a cotas teóricas",
        fontsize=14,
        fontweight="bold",
        y=1.01,
    )
    plt.tight_layout()
    fig.savefig(destino, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return destino

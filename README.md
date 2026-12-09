# Proyecto 7: Coeficientes binomiales, identidades y teorema del binomio

**Universidad Nacional de Juliaca (UNAJ)**  
Escuela Profesional de Ingeniería de Software y Sistemas  
Curso: Estructuras Discretas I (070234) — III Ciclo, Semestre 2026-2  
Docente: Dr. Fidel Huanco Ramos
## Integrantes del Equipo — Estructuras Discretas (UNAJ)
- Daniel Antonio Ortega Quispe
- Oliver Max Mamani Mamani
- Huaman Canaza Williams Joaquin
- Giovani Larico Calsina
- Sucasaca Machaca Nelson Nil
## Instalación

```bash
python -m venv .venv
# En Windows:
.venv\Scripts\activate
# En Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

## Ejecución de pruebas automatizadas

```bash
pytest -v
```

## Regeneración de experimentos, tablas CSV y figuras (300 dpi)

Un solo comando ejecuta las 30 repeticiones con semilla fija (`42`), guarda los resultados en `datos/` y genera las tres figuras en `experimentos/figuras/`:

```bash
python -m experimentos.ejecutar_experimentos
```

## Ejecución de la interfaz web

```bash
streamlit run app.py
```

## Declaración de herramientas y librerías de terceros

- **Núcleo (`nucleo/`):** Implementado íntegramente por el equipo usando exclusivamente la biblioteca estándar de Python.
- **Contraste y estadística:** `math.comb`, `sympy` (contraste de resultados), `scipy` (regresión lineal log-log), `pytest` e `hypothesis` (pruebas unitarias y basadas en propiedades).
- **Interfaz y visualización:** `streamlit`, `matplotlib` y `plotly`.

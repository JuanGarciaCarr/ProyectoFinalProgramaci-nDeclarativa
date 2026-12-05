"""
benchmark.py
------------
Compara el tiempo REAL de ejecución de las 15 reglas en:
    - Prolog sin tabling
    - Prolog con tabling (:- table)
    - Python (versión imperativa)

Tamaños: el dataset original (210 registros reales del SRI) y copias más
grandes que conservan la misma estructura (las 210 filas se repiten con
Id nuevos).

Medición: cada configuración ejecuta las 15 reglas REPETICIONES veces
(como si un usuario hiciera varias consultas seguidas). Se repite la
medición 3 veces y se toma la mediana. El tiempo de carga de los datos
NO se cuenta: solo el tiempo de responder las reglas.

Uso:
    python benchmark.py            -> 210, 2 100, 21 000 y 210 000 registros
    python benchmark.py --rapido   -> 210, 2 100 y 21 000 registros (archivos *_rapido)
    python benchmark.py --solo-grafica -> redibuja la gráfica del último CSV
Genera: resultados/benchmark.csv y resultados/grafica_rendimiento.png
"""
import csv
import platform
import statistics
import sys
import time
from pathlib import Path

import conexion_prolog as prolog
import ventas_python as python
from preparar_datos import escribir_hechos_prolog

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "datos" / "benchmark"
RESULTADOS = RAIZ / "resultados"
REPETICIONES = 5
MEDICIONES = 3


def generar_dataset(factor):
    """Crea ventas_xN.csv y hechos_xN.pl repitiendo las filas originales N veces."""
    CARPETA.mkdir(parents=True, exist_ok=True)
    ruta_csv = CARPETA / f"ventas_x{factor}.csv"
    ruta_pl = CARPETA / f"hechos_x{factor}.pl"
    if ruta_csv.exists() and ruta_pl.exists():
        return ruta_csv, ruta_pl
    with open(RAIZ / "datos" / "ventas.csv", encoding="utf-8") as f:
        originales = list(csv.DictReader(f))
    with open(RAIZ / "datos" / "catalogo_geografico.csv", encoding="utf-8") as f:
        catalogo = [(r["canton"], r["provincia"]) for r in csv.DictReader(f)]
    ventas = []
    for copia in range(factor):
        for fila in originales:
            nueva = dict(fila)
            nueva["id"] = copia * len(originales) + int(fila["id"])
            ventas.append(nueva)
    with open(ruta_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(originales[0].keys()))
        w.writeheader()
        w.writerows(ventas)
    escribir_hechos_prolog(ventas, catalogo, ruta_pl)
    return ruta_csv, ruta_pl


def medir_python(ruta_csv):
    python.cargar_datos(ruta_csv, cargar_aprendido=False)
    tiempos = []
    for _ in range(MEDICIONES):
        inicio = time.perf_counter()
        for _ in range(REPETICIONES):
            python.todos_los_resultados()
        tiempos.append((time.perf_counter() - inicio) * 1000)
    return statistics.median(tiempos)


def medir_prolog(ruta_pl, con_tabling):
    banderas = {"pd4_hechos": prolog.atomo(ruta_pl.as_posix())}
    if not con_tabling:
        banderas["pd4_sin_tabling"] = "true"
    objetivo = ", ".join([f"medir_rendimiento({REPETICIONES})"] * MEDICIONES)
    lineas = prolog.ejecutar(objetivo, banderas=banderas, tiempo_max=3600)
    tiempos = [float(l.split("|")[1]) for l in lineas if l.startswith("TIEMPO_MS")]
    return statistics.median(tiempos)


def coinciden(ruta_csv, ruta_pl):
    """Comprueba que Prolog y Python den lo mismo también con datos grandes."""
    python.cargar_datos(ruta_csv, cargar_aprendido=False)
    py = [(r, c, python.formatear(v)) for r, c, v in python.todos_los_resultados()]
    banderas = {"pd4_hechos": prolog.atomo(ruta_pl.as_posix())}
    pl = [tuple(l.split("|", 2))
          for l in prolog.ejecutar("imprimir_resultados", banderas=banderas, tiempo_max=3600)]
    return py == pl


def grafica(filas, sufijo=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    tam = [int(f["registros"]) for f in filas]
    series = [("Prolog sin tabling", "prolog_sin_tabling_ms", "#f47230"),
              ("Prolog con tabling", "prolog_con_tabling_ms", "#257de0"),
              ("Python", "python_ms", "#00b894")]
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
    for nombre, campo, color in series:
        valores = [f[campo] for f in filas]
        ax.plot(tam, valores, marker="o", markersize=6, linewidth=2,
                color=color, label=nombre)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(tam)
    ax.set_xticklabels([f"{t:,}".replace(",", " ") for t in tam])
    ax.set_xlabel("Número de registros (escala logarítmica)")
    ax.set_ylabel(f"Tiempo en ms para {REPETICIONES} rondas\nde las 15 reglas (escala log.)")
    ax.set_title("Tiempo de ejecución de las 15 reglas: Prolog vs Python",
                 loc="left", fontsize=12)
    ax.grid(True, which="major", color="#e6e6e6", linewidth=0.8)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#999999")
    ax.legend(frameon=False, loc="upper left")
    ax.set_xlim(tam[0] * 0.7, tam[-1] * 1.5)
    fig.tight_layout()
    fig.savefig(RESULTADOS / f"grafica_rendimiento{sufijo}.png")
    plt.close(fig)


def main():
    if "--solo-grafica" in sys.argv:   # redibuja la gráfica con el CSV existente
        with open(RESULTADOS / "benchmark.csv", encoding="utf-8") as f:
            filas = [{k: (v if k == "coinciden" else float(v)) for k, v in fila.items()}
                     for fila in csv.DictReader(f)]
        grafica(filas)
        return
    rapido = "--rapido" in sys.argv
    factores = [1, 10, 100] if rapido else [1, 10, 100, 1000]
    with open(RAIZ / "datos" / "ventas.csv", encoding="utf-8") as f:
        n_original = sum(1 for _ in csv.DictReader(f))
    sufijo = "_rapido" if rapido else ""
    RESULTADOS.mkdir(exist_ok=True)
    version_pl = prolog.ejecutar(
        "current_prolog_flag(version_data, swi(A,B,C,_)), format('~w.~w.~w~n', [A,B,C])")[0]
    print(f"Python {platform.python_version()} | SWI-Prolog {version_pl} | "
          f"{platform.system()} {platform.machine()}")
    print(f"Cada medición = {REPETICIONES} rondas de las 15 reglas; mediana de {MEDICIONES}.\n")
    print(f"{'Registros':>9} | {'Prolog sin tabling':>18} | {'Prolog con tabling':>18} | "
          f"{'Python':>10} | Coinciden")
    filas = []
    for factor in factores:
        ruta_csv, ruta_pl = generar_dataset(factor)
        fila = {
            "registros": n_original * factor,
            "prolog_sin_tabling_ms": round(medir_prolog(ruta_pl, False), 2),
            "prolog_con_tabling_ms": round(medir_prolog(ruta_pl, True), 2),
            "python_ms": round(medir_python(ruta_csv), 2),
            "coinciden": "SI" if coinciden(ruta_csv, ruta_pl) else "NO",
        }
        filas.append(fila)
        print(f"{fila['registros']:>9} | {fila['prolog_sin_tabling_ms']:>15.2f} ms | "
              f"{fila['prolog_con_tabling_ms']:>15.2f} ms | {fila['python_ms']:>7.2f} ms | "
              f"{fila['coinciden']}")
    python.cargar_datos()

    with open(RESULTADOS / f"benchmark{sufijo}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    with open(RESULTADOS / f"benchmark_equipo{sufijo}.txt", "w", encoding="utf-8") as f:
        f.write(f"Python {platform.python_version()}\nSWI-Prolog {version_pl}\n"
                f"{platform.system()} {platform.release()} {platform.machine()}\n"
                f"{platform.processor()}\n"
                f"Repeticiones por medición: {REPETICIONES}; mediana de {MEDICIONES}\n")
    try:
        grafica(filas, sufijo)
        print(f"\nGráfica: resultados/grafica_rendimiento{sufijo}.png")
    except ImportError:
        print("\nPara la gráfica instale matplotlib:  pip install matplotlib")
    print(f"Tabla:   resultados/benchmark{sufijo}.csv")


if __name__ == "__main__":
    main()

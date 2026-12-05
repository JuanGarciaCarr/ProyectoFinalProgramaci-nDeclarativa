"""
comparacion.py
--------------
Comprobaciones básicas del proyecto:

  1. Prolog vs Python: las 15 reglas deben dar exactamente lo mismo.
  2. Ambas versiones vs la hoja Referencia_Verificacion del Excel.
  3. Casos de prueba representativos (incluye cantones y sectores
     que no existen).

Uso:
    python comparacion.py
Genera: resultados/comparacion.csv, resultados/verificacion_referencia.csv
        y resultados/casos_prueba.csv
"""
import csv
from pathlib import Path

import conexion_prolog as prolog
import ventas_python as python

RAIZ = Path(__file__).resolve().parent.parent
RESULTADOS = RAIZ / "resultados"


def comparar_todo():
    """Devuelve filas (regla, clave, valor_prolog, valor_python, coincide)."""
    python.cargar_datos()   # relee también lo aprendido
    res_prolog = {(r, c): v for r, c, v in prolog.todos_los_resultados()}
    res_python = {(r, c): python.formatear(v) for r, c, v in python.todos_los_resultados()}
    claves = list(res_prolog) + [k for k in res_python if k not in res_prolog]
    filas = []
    for regla, clave in claves:
        vp = res_prolog.get((regla, clave), "(falta)")
        vy = res_python.get((regla, clave), "(falta)")
        filas.append((regla, clave, vp, vy, vp == vy))
    return filas


# Indicador del Excel -> (regla, clave) del programa
def ubicar_indicador(nombre):
    if nombre == "Cantidad de registros":
        return ("R6", "numero_de_registros")
    if nombre.startswith("Total general"):
        return ("R6", "total_usd")
    if nombre.startswith("Promedio"):
        return ("R7", "promedio")
    if nombre == "Sector con mayores ventas":
        return ("R13", "sector")
    if nombre == "Sector con menores ventas":
        return ("R14", "sector")
    tipo, clave = nombre.split(": ")
    return ({"Ventas provincia": "R4", "Ventas cantón": "R3",
             "Ventas sector": "R5", "Ventas mes": "R10"}[tipo], clave)


def iguales(esperado, obtenido):
    try:
        return abs(float(esperado) - float(obtenido)) < 0.005
    except ValueError:
        return str(esperado) == str(obtenido)


def verificar_referencia(filas_comparacion=None):
    """Compara contra datos/referencia.csv (valores del Excel)."""
    filas_comparacion = filas_comparacion or comparar_todo()
    valores = {(r, c): (vp, vy) for r, c, vp, vy, _ in filas_comparacion}
    salida = []
    with open(RAIZ / "datos" / "referencia.csv", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            regla, clave = ubicar_indicador(fila["indicador"])
            vp, vy = valores.get((regla, clave), ("(falta)", "(falta)"))
            esperado = fila["valor_esperado"]
            salida.append((fila["indicador"], esperado, vp, vy,
                           iguales(esperado, vp) and iguales(esperado, vy)))
    return salida


# (descripción, regla, parámetro, resultado esperado)
#  resultado esperado = lista de (clave, valor); [] significa "sin resultados"
CASOS = [
    ("Provincia de un cantón", "provincia_de", "Paute", [("Paute", "Azuay")]),
    ("Cantones de una provincia (backtracking)", "cantones_de", "Azuay",
     [("Cuenca", "Azuay"), ("Gualaceo", "Azuay"), ("Paute", "Azuay")]),
    ("Jerarquía recursiva de Loja", "dentro_de", "Loja", [("Loja", "Loja > Ecuador")]),
    ("Ventas del cantón Cuenca", "ventas_canton", "Cuenca",
     [("Cuenca", "3757847867.34")]),
    ("Ventas de la provincia Loja", "ventas_provincia", "Loja",
     [("Loja", "607477454.75")]),
    ("Ventas de enero 2026", "ventas_mes", "2026-01", [("2026-01", "5468431818.88")]),
    ("Registros mayores a 3 000 millones USD", "ventas_mayores_a", 3000000000,
     [("> 3000000000", "29,64,99,134,169,204")]),
    ("Cantón líder de Azuay", "canton_lider", "Azuay", [("Azuay", "Cuenca")]),
    ("Cantón inexistente (error esperado)", "ventas_canton", "Machala", []),
    ("Sector inexistente (error esperado)", "ventas_sector", "Mineria", []),
    ("Mes sin ventas (error esperado)", "ventas_mes", "2026-12", []),
]


def casos_de_prueba():
    python.cargar_datos()
    salida = []
    for descripcion, regla, param, esperado in CASOS:
        rp = [tuple(x) for x in prolog.responder(regla, param)]
        ry = [tuple(x) for x in python.responder(regla, param)]
        salida.append((descripcion, f"{regla}({param})", str(esperado or "sin resultados"),
                       str(rp or "sin resultados"), str(ry or "sin resultados"),
                       rp == esperado and ry == esperado))
    return salida


def guardar_csv(nombre, encabezado, filas):
    RESULTADOS.mkdir(exist_ok=True)
    with open(RESULTADOS / nombre, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(encabezado)
        for fila in filas:
            w.writerow([("SI" if x else "NO") if isinstance(x, bool) else x for x in fila])


def main():
    filas = comparar_todo()
    ok = sum(1 for f in filas if f[4])
    guardar_csv("comparacion.csv",
                ["regla", "clave", "prolog", "python", "coincide"], filas)
    print(f"1) Prolog vs Python: {ok}/{len(filas)} resultados coinciden")
    for f in filas:
        if not f[4]:
            print("   DIFERENCIA:", f)

    ref = verificar_referencia(filas)
    ok_ref = sum(1 for f in ref if f[4])
    guardar_csv("verificacion_referencia.csv",
                ["indicador", "esperado_excel", "prolog", "python", "coincide"], ref)
    print(f"2) Hoja de referencia del Excel: {ok_ref}/{len(ref)} indicadores coinciden")
    for f in ref:
        if not f[4]:
            print("   DIFERENCIA:", f)
    if ok_ref < len(ref):
        print("   (Si enseñó registros nuevos, la referencia del Excel ya no aplica.)")

    casos = casos_de_prueba()
    ok_casos = sum(1 for f in casos if f[5])
    guardar_csv("casos_prueba.csv",
                ["caso", "consulta", "esperado", "prolog", "python", "correcto"], casos)
    print(f"3) Casos de prueba: {ok_casos}/{len(casos)} correctos")
    for f in casos:
        print(f"   [{'OK' if f[5] else 'FALLA'}] {f[0]}")
    print("Archivos guardados en la carpeta resultados/")


if __name__ == "__main__":
    main()

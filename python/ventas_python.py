"""
ventas_python.py
----------------
Versión IMPERATIVA (línea base) de las mismas 15 reglas de ventas_prolog.pl.

Estilo deliberadamente sencillo: listas, diccionarios y bucles 'for'.
Cada función recorre los datos paso a paso, igual que haría un estudiante
en un primer curso de programación.

Uso:
    python ventas_python.py              -> imprime las 15 reglas
"""
import csv
import json
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_VENTAS = RAIZ / "datos" / "ventas.csv"
ARCHIVO_CATALOGO = RAIZ / "datos" / "catalogo_geografico.csv"
ARCHIVO_APRENDIDO = RAIZ / "datos" / "aprendido_python.json"

# ------------------------------------------------------------------
# Datos en memoria (equivalen a los hechos de Prolog)
# ------------------------------------------------------------------
VENTAS = []          # lista de diccionarios
CANTON_EN = {}       # canton -> provincia
PROVINCIA_EN = {}    # provincia -> pais
SECTORES = set()
APRENDIDO = {"cantones": [], "provincias": [], "sectores": [], "ventas": []}


def cargar_datos(ruta_ventas=ARCHIVO_VENTAS, cargar_aprendido=True):
    """Lee el catálogo, las ventas y (opcional) lo aprendido."""
    VENTAS.clear()
    CANTON_EN.clear()
    PROVINCIA_EN.clear()
    SECTORES.clear()

    with open(ARCHIVO_CATALOGO, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            CANTON_EN[fila["canton"]] = fila["provincia"]
            PROVINCIA_EN[fila["provincia"]] = "Ecuador"

    with open(ruta_ventas, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            venta = {
                "id": int(fila["id"]),
                "anio": int(fila["anio"]), "mes": int(fila["mes"]),
                "canton": fila["canton"],
                "provincia": fila["provincia"],
                "sector": fila["sector"],
                "locales": float(fila["ventas_locales"]),
                "exportaciones": float(fila["exportaciones"]),
                "total": float(fila["total"]),
            }
            VENTAS.append(venta)
            SECTORES.add(venta["sector"])

    APRENDIDO.update({"cantones": [], "provincias": [], "sectores": [], "ventas": []})
    if cargar_aprendido and ARCHIVO_APRENDIDO.exists():
        with open(ARCHIVO_APRENDIDO, encoding="utf-8") as f:
            guardado = json.load(f)
        for provincia in guardado.get("provincias", []):
            PROVINCIA_EN[provincia] = "Ecuador"
        for canton, provincia in guardado.get("cantones", []):
            CANTON_EN[canton] = provincia
        for sector in guardado.get("sectores", []):
            SECTORES.add(sector)
        for venta in guardado.get("ventas", []):
            VENTAS.append(venta)
        APRENDIDO.update(guardado)


# ------------------------------------------------------------------
# Jerarquía geográfica
# ------------------------------------------------------------------
def superior(lugar):
    """Un paso hacia arriba: ('canton','Cuenca') -> ('provincia','Azuay')."""
    nivel, nombre = lugar
    if nivel == "canton" and nombre in CANTON_EN:
        return ("provincia", CANTON_EN[nombre])
    if nivel == "provincia" and nombre in PROVINCIA_EN:
        return ("pais", PROVINCIA_EN[nombre])
    return None


# R2. Todos los lugares superiores (bucle while, estilo imperativo)
def dentro_de(lugar):
    resultado = []
    actual = superior(lugar)
    while actual is not None:
        resultado.append(actual)
        actual = superior(actual)
    return resultado


def esta_dentro_de(lugar, otro):
    return otro in dentro_de(lugar)


def cantones():
    return sorted(CANTON_EN)


def provincias():
    return sorted(PROVINCIA_EN)


def sectores():
    return sorted(SECTORES)


def meses():
    lista = set()
    for v in VENTAS:
        lista.add((v["anio"], v["mes"]))
    return sorted(lista)


# ------------------------------------------------------------------
# LAS 15 REGLAS  (devuelven None cuando la consulta no tiene sentido,
# igual que el 'false' de Prolog)
# ------------------------------------------------------------------

# R1
def provincia_de(canton):
    return CANTON_EN.get(canton)


def cantones_de(provincia):          # R1 en sentido inverso
    return [c for c in cantones() if CANTON_EN[c] == provincia]


# R3
def ventas_canton(canton):
    if canton not in CANTON_EN:
        return None
    total = 0
    for v in VENTAS:
        if v["canton"] == canton:
            total += v["total"]
    return total


# R4  (la venta de un cantón cuenta para su provincia, vía la jerarquía)
def ventas_provincia(provincia):
    if provincia not in PROVINCIA_EN:
        return None
    total = 0
    for v in VENTAS:
        if esta_dentro_de(("canton", v["canton"]), ("provincia", provincia)):
            total += v["total"]
    return total


# R5
def ventas_sector(sector):
    if sector not in SECTORES:
        return None
    total = 0
    for v in VENTAS:
        if v["sector"] == sector:
            total += v["total"]
    return total


# R6
def total_general():
    total = 0
    for v in VENTAS:
        total += v["total"]
    return total


def numero_registros():
    return len(VENTAS)


# R7
def promedio_venta():
    if len(VENTAS) == 0:
        return None
    return total_general() / len(VENTAS)


# R8  (registros cantón-mes del sector con exportaciones mayores a cero)
def meses_con_exportaciones(sector):
    if sector not in SECTORES:
        return None
    n = 0
    for v in VENTAS:
        if v["sector"] == sector and v["exportaciones"] > 0:
            n += 1
    return n


# R9
def exportaciones_sector(sector):
    if sector not in SECTORES:
        return None
    total = 0
    for v in VENTAS:
        if v["sector"] == sector:
            total += v["exportaciones"]
    return total


# R10
def ventas_mes(anio, mes):
    if (anio, mes) not in meses():
        return None
    total = 0
    for v in VENTAS:
        if v["anio"] == anio and v["mes"] == mes:
            total += v["total"]
    return total


# R11
def ventas_sector_provincia(sector, provincia):
    if sector not in SECTORES or provincia not in PROVINCIA_EN:
        return None
    total = 0
    for v in VENTAS:
        if v["sector"] == sector and esta_dentro_de(
                ("canton", v["canton"]), ("provincia", provincia)):
            total += v["total"]
    return total


# R12
def ventas_mayores_a(umbral):
    return [v["id"] for v in VENTAS if v["total"] > umbral]


def ventas_menores_a(umbral):
    return [v["id"] for v in VENTAS if v["total"] < umbral]


# R13
def sector_mayor_venta():
    mejor = None
    for p in sectores():
        t = ventas_sector(p)
        if mejor is None or t > mejor[1]:
            mejor = (p, t)
    return mejor


# R14
def sector_menor_venta():
    peor = None
    for p in sectores():
        t = ventas_sector(p)
        if peor is None or t < peor[1]:
            peor = (p, t)
    return peor


# R15
def canton_lider(provincia):
    if provincia not in PROVINCIA_EN:
        return None
    mejor = None
    for c in cantones_de(provincia):
        t = ventas_canton(c)
        if mejor is None or t > mejor[1]:
            mejor = (c, t)
    return mejor


# Regla de control V1
def ventas_inconsistentes():
    return [v["id"] for v in VENTAS if CANTON_EN.get(v["canton"]) != v["provincia"]]


# ------------------------------------------------------------------
# Aprendizaje y persistencia (archivo JSON)
# ------------------------------------------------------------------
def guardar_aprendido():
    with open(ARCHIVO_APRENDIDO, "w", encoding="utf-8") as f:
        json.dump(APRENDIDO, f, ensure_ascii=False, indent=2)


def aprender_canton(canton, provincia):
    if canton in CANTON_EN:
        return f"YA_EXISTE|El cantón {canton} ya pertenece a {CANTON_EN[canton]}"
    if provincia not in PROVINCIA_EN:
        PROVINCIA_EN[provincia] = "Ecuador"
        APRENDIDO["provincias"].append(provincia)
    CANTON_EN[canton] = provincia
    APRENDIDO["cantones"].append([canton, provincia])
    guardar_aprendido()
    return f"OK|Aprendido: {canton} pertenece a {provincia}"


def aprender_venta(anio, mes, canton, sector, locales, exportaciones):
    if canton not in CANTON_EN:
        return f"ERROR|El cantón {canton} no existe. Enséñelo primero."
    nuevo_id = max(v["id"] for v in VENTAS) + 1
    locales, exportaciones = float(locales), float(exportaciones)
    total = math.floor((locales + exportaciones) * 100 + 0.5) / 100.0
    if sector not in SECTORES:
        SECTORES.add(sector)
        APRENDIDO["sectores"].append(sector)
    venta = {"id": nuevo_id, "anio": anio, "mes": mes,
             "canton": canton, "provincia": CANTON_EN[canton],
             "sector": sector, "locales": locales,
             "exportaciones": exportaciones, "total": total}
    VENTAS.append(venta)
    APRENDIDO["ventas"].append(venta)
    guardar_aprendido()
    return f"OK|Registro {nuevo_id} aprendido (total {total:.2f})"


def olvidar_venta(id_venta):
    for venta in APRENDIDO["ventas"]:
        if venta["id"] == id_venta:
            APRENDIDO["ventas"].remove(venta)
            VENTAS.remove(venta)
            guardar_aprendido()
            return f"OK|Registro {id_venta} eliminado"
    return f"ERROR|El registro {id_venta} no es un registro aprendido"


def olvidar_todo():
    if ARCHIVO_APRENDIDO.exists():
        ARCHIVO_APRENDIDO.unlink()
    cargar_datos()
    return "OK|Conocimiento aprendido eliminado"


# ------------------------------------------------------------------
# Salida con el mismo formato que Prolog: Regla|Clave|Valor
# ------------------------------------------------------------------
def formatear(valor):
    if isinstance(valor, float):
        return f"{valor:.2f}"
    return str(valor)


def _lista(valor, todos):
    return todos() if valor is None else [valor]


def resultado_regla(regla, param=None):
    """Devuelve una lista de pares (clave, valor) para una regla."""
    salida = []
    if regla == "provincia_de":
        for c in _lista(param, cantones):
            if provincia_de(c) is not None:
                salida.append((c, provincia_de(c)))
    elif regla == "cantones_de":
        for p in _lista(param, provincias):
            for c in cantones_de(p):
                salida.append((c, p))
    elif regla == "dentro_de":
        for c in _lista(param, cantones):
            nombres = [nombre for _, nombre in dentro_de(("canton", c))]
            if nombres:
                salida.append((c, " > ".join(nombres)))
    elif regla == "ventas_canton":
        for c in _lista(param, cantones):
            t = ventas_canton(c)
            if t is not None:
                salida.append((c, t))
    elif regla == "ventas_provincia":
        for p in _lista(param, provincias):
            t = ventas_provincia(p)
            if t is not None:
                salida.append((p, t))
    elif regla == "ventas_sector":
        for p in _lista(param, sectores):
            t = ventas_sector(p)
            if t is not None:
                salida.append((p, t))
    elif regla == "total_general":
        salida.append(("numero_de_registros", numero_registros()))
        salida.append(("total_usd", total_general()))
    elif regla == "promedio_venta":
        if promedio_venta() is not None:
            salida.append(("promedio", promedio_venta()))
    elif regla == "meses_con_exportaciones":
        for p in _lista(param, sectores):
            n = meses_con_exportaciones(p)
            if n is not None:
                salida.append((p, n))
    elif regla == "exportaciones_sector":
        for p in _lista(param, sectores):
            u = exportaciones_sector(p)
            if u is not None:
                salida.append((p, u))
    elif regla == "ventas_mes":
        if param is None:
            lista = meses()
        else:
            a, m = param.split("-")
            lista = [(int(a), int(m))]
        for a, m in lista:
            t = ventas_mes(a, m)
            if t is not None:
                salida.append((f"{a}-{m:02d}", t))
    elif regla == "ventas_sector_provincia":
        for pr in _lista(param, sectores):
            for pv in provincias():
                t = ventas_sector_provincia(pr, pv)
                if t is not None:
                    salida.append((f"{pr}/{pv}", t))
    elif regla == "ventas_mayores_a":
        ids = ventas_mayores_a(param)
        salida.append((f"> {param}", ",".join(str(i) for i in ids)))
    elif regla == "ventas_menores_a":
        ids = ventas_menores_a(param)
        salida.append((f"< {param}", ",".join(str(i) for i in ids)))
    elif regla == "sector_mayor_venta":
        r = sector_mayor_venta()
        if r:
            salida += [("sector", r[0]), ("total", r[1])]
    elif regla == "sector_menor_venta":
        r = sector_menor_venta()
        if r:
            salida += [("sector", r[0]), ("total", r[1])]
    elif regla == "canton_lider":
        for p in _lista(param, provincias):
            r = canton_lider(p)
            if r:
                salida.append((p, r[0]))
    elif regla == "venta_inconsistente":
        salida.append(("inconsistentes", len(ventas_inconsistentes())))
    return salida


REGLAS = [
    ("R1", "provincia_de", None),
    ("R2", "dentro_de", None),
    ("R3", "ventas_canton", None),
    ("R4", "ventas_provincia", None),
    ("R5", "ventas_sector", None),
    ("R6", "total_general", None),
    ("R7", "promedio_venta", None),
    ("R8", "meses_con_exportaciones", None),
    ("R9", "exportaciones_sector", None),
    ("R10", "ventas_mes", None),
    ("R11", "ventas_sector_provincia", None),
    ("R12", "ventas_mayores_a", 3000000000),
    ("R12", "ventas_menores_a", 120000),
    ("R13", "sector_mayor_venta", None),
    ("R14", "sector_menor_venta", None),
    ("R15", "canton_lider", None),
    ("V1", "venta_inconsistente", None),
]


def todos_los_resultados():
    resultados = []
    for id_regla, nombre, param in REGLAS:
        for clave, valor in resultado_regla(nombre, param):
            resultados.append((id_regla, clave, valor))
    return resultados


def responder(regla, param=None):
    """Igual que responder/2 de Prolog: lista de (clave, texto)."""
    return [(clave, formatear(valor)) for clave, valor in resultado_regla(regla, param)]


cargar_datos()

if __name__ == "__main__":
    for id_regla, clave, valor in todos_los_resultados():
        print(f"{id_regla}|{clave}|{formatear(valor)}")

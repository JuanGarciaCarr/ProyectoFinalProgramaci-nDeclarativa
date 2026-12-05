"""
extraer_sri.py
--------------
Construye el Excel del proyecto (datos/PD4_Dataset_Ventas_y_Referencia.xlsx)
a partir de los DATOS REALES del Servicio de Rentas Internas (SRI):

    datos/fuente/sri_ventas_2026.csv
    Conjunto de datos «Ventas_Compras 2026» (recurso sri_ventas_2026),
    Portal de Datos Abiertos del Ecuador, licencia CC BY.
    Ventas declaradas por mes, provincia, cantón y sector económico
    (CIIU, nivel 1), en dólares.

Selección usada en el proyecto:
    - Periodo: enero a junio de 2026 (todos los meses del archivo).
    - Cantones: Cuenca, Gualaceo, Paute (Azuay); Loja, Catamayo (Loja);
      Quito, Cayambe (Pichincha).
    - Sectores CIIU: A, C, F, G, I.
    -> 7 cantones x 5 sectores x 6 meses = 210 registros.

No se modifica ningún valor del SRI: solo se calcula
    Ventas_Locales_USD = TOTAL_VENTAS - EXPORTACIONES
para que cada registro cumpla  locales + exportaciones = total.

La hoja Referencia_Verificacion se calcula aquí, de forma independiente
de los programas en Prolog y en Python, con aritmética decimal exacta.

Necesita openpyxl:  pip install openpyxl
Uso:  python extraer_sri.py      (después:  python preparar_datos.py)
"""
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = RAIZ / "datos" / "fuente" / "sri_ventas_2026.csv"
EXCEL = RAIZ / "datos" / "PD4_Dataset_Ventas_y_Referencia.xlsx"

CITA = ("Servicio de Rentas Internas (SRI). (2026). Ventas_Compras 2026: "
        "sri_ventas_2026 [Conjunto de datos]. Portal de Datos Abiertos del Ecuador. "
        "https://www.datosabiertos.gob.ec/dataset/?organization="
        "sri-servicio-de-rentas-internas&tags=ventas")

# Cantón (como lo escribe el SRI) -> (nombre en el proyecto, provincia)
CANTONES = {
    "CUENCA": ("Cuenca", "Azuay"),
    "GUALACEO": ("Gualaceo", "Azuay"),
    "PAUTE": ("Paute", "Azuay"),
    "LOJA": ("Loja", "Loja"),
    "CATAMAYO": ("Catamayo", "Loja"),
    "QUITO": ("Quito", "Pichincha"),
    "CAYAMBE": ("Cayambe", "Pichincha"),
}
PROVINCIAS_SRI = {"AZUAY": "Azuay", "LOJA": "Loja", "PICHINCHA": "Pichincha"}

# Código CIIU nivel 1 -> (nombre corto usado en las reglas, descripción CIIU 4.0)
SECTORES = {
    "A": ("Agricultura", "Agricultura, ganadería, silvicultura y pesca"),
    "C": ("Manufactura", "Industrias manufactureras"),
    "F": ("Construccion", "Construcción"),
    "G": ("Comercio", "Comercio al por mayor y al por menor; reparación de "
                      "vehículos automotores y motocicletas"),
    "I": ("Alojamiento", "Actividades de alojamiento y de servicio de comidas"),
}

CENT = Decimal("0.01")


def dec(texto):
    """'2592744,4200' (formato del SRI) -> Decimal('2592744.42')."""
    return Decimal(texto.replace(",", ".")).quantize(CENT, ROUND_HALF_UP)


def leer_fuente():
    filas = []
    with open(FUENTE, encoding="latin-1", newline="") as f:
        for fila in csv.DictReader(f, delimiter="|"):
            if (fila["CANTON"] in CANTONES and fila["CODIGO_SECTOR_N1"] in SECTORES
                    and fila["PROVINCIA"] in PROVINCIAS_SRI):
                canton, provincia = CANTONES[fila["CANTON"]]
                # el nombre del cantón se repite en otras provincias: se exige
                # que la provincia del SRI sea la del catálogo
                if PROVINCIAS_SRI[fila["PROVINCIA"]] != provincia:
                    continue
                filas.append(fila)
    orden_c = list(CANTONES)
    orden_s = list(SECTORES)
    filas.sort(key=lambda x: (int(x["MES"]), orden_c.index(x["CANTON"]),
                              orden_s.index(x["CODIGO_SECTOR_N1"])))
    return filas


def construir_registros(filas):
    registros = []
    for i, fila in enumerate(filas, start=1):
        canton, provincia = CANTONES[fila["CANTON"]]
        sector, _ = SECTORES[fila["CODIGO_SECTOR_N1"]]
        total = dec(fila["TOTAL_VENTAS"])
        export = dec(fila["EXPORTACIONES"])
        registros.append({
            "id": i,
            "anio": int(fila["AÑO"]),
            "mes": int(fila["MES"]),
            "canton": canton,
            "provincia": provincia,
            "ciiu": fila["CODIGO_SECTOR_N1"],
            "sector": sector,
            "locales": total - export,
            "exportaciones": export,
            "total": total,
        })
    return registros


def referencia(registros):
    """Valores esperados (aritmética decimal, redondeo a 2 decimales)."""
    def r2(x):
        return x.quantize(CENT, ROUND_HALF_UP)

    total = sum(r["total"] for r in registros)
    n = len(registros)
    por = defaultdict(lambda: defaultdict(Decimal))
    for r in registros:
        por["provincia"][r["provincia"]] += r["total"]
        por["canton"][r["canton"]] += r["total"]
        por["sector"][r["sector"]] += r["total"]
        por["mes"][f"{r['anio']}-{r['mes']:02d}"] += r["total"]
    mayor = max(por["sector"].items(), key=lambda kv: kv[1])[0]
    menor = min(por["sector"].items(), key=lambda kv: kv[1])[0]
    filas = [
        ("Cantidad de registros", n, "Contar filas de Datos_Ventas", "=COUNTA(Datos_Ventas!A2:A211)"),
        ("Total general de ventas (USD)", float(r2(total)), "Suma de Total_Ventas_USD",
         "=SUM(Datos_Ventas!J2:J211)"),
        ("Promedio por registro (USD)", float(r2(total / n)), "Promedio de Total_Ventas_USD",
         "=AVERAGE(Datos_Ventas!J2:J211)"),
        ("Sector con mayores ventas", mayor, "Suma de Total_Ventas_USD por Sector", ""),
        ("Sector con menores ventas", menor, "Suma de Total_Ventas_USD por Sector", ""),
    ]
    for clave, etiqueta, col in (("provincia", "Ventas provincia", "E"),
                                 ("canton", "Ventas cantón", "D"),
                                 ("sector", "Ventas sector", "G")):
        for nombre in sorted(por[clave]):
            filas.append((f"{etiqueta}: {nombre}", float(r2(por[clave][nombre])),
                          f"Suma de Total_Ventas_USD donde {col} = {nombre}",
                          f'=SUMIF(Datos_Ventas!{col}2:{col}211,"{nombre}",Datos_Ventas!J2:J211)'))
    for mes in sorted(por["mes"]):
        m = int(mes.split("-")[1])
        filas.append((f"Ventas mes: {mes}", float(r2(por["mes"][mes])),
                      f"Suma de Total_Ventas_USD donde Mes = {m}",
                      f"=SUMIF(Datos_Ventas!C2:C211,{m},Datos_Ventas!J2:J211)"))
    return filas


def escribir_excel(filas_fuente, registros, ref):
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill

    azul = PatternFill("solid", fgColor="1F4E78")
    blanco = Font(bold=True, color="FFFFFF")
    libro = openpyxl.Workbook()

    def encabezado(hoja, columnas, anchos):
        hoja.append(columnas)
        for celda in hoja[1]:
            celda.fill, celda.font = azul, blanco
            celda.alignment = Alignment(vertical="center", wrap_text=True)
        for letra, ancho in zip("ABCDEFGHIJKLMNOPQRS", anchos):
            hoja.column_dimensions[letra].width = ancho
        hoja.freeze_panes = "A2"

    # 1. Datos_Ventas
    hoja = libro.active
    hoja.title = "Datos_Ventas"
    encabezado(hoja, ["ID_Registro", "Anio", "Mes", "Canton", "Provincia", "Codigo_CIIU",
                      "Sector", "Ventas_Locales_USD", "Exportaciones_USD", "Total_Ventas_USD"],
               [12, 8, 6, 14, 14, 13, 16, 22, 20, 20])
    for r in registros:
        hoja.append([r["id"], r["anio"], r["mes"], r["canton"], r["provincia"], r["ciiu"],
                     r["sector"], float(r["locales"]), float(r["exportaciones"]),
                     float(r["total"])])
    for fila in hoja.iter_rows(min_row=2, min_col=8, max_col=10):
        for celda in fila:
            celda.number_format = "#,##0.00"

    # 2. Catalogo_Geografico
    hoja = libro.create_sheet("Catalogo_Geografico")
    encabezado(hoja, ["Canton", "Provincia", "Referencia de relacion"], [16, 16, 70])
    for canton, provincia in CANTONES.values():
        hoja.append([canton, provincia, "Provincia y cantón tal como los registra el SRI "
                                        "(división político-administrativa del Ecuador)"])

    # 3. Sectores
    hoja = libro.create_sheet("Sectores_CIIU")
    encabezado(hoja, ["Codigo_CIIU", "Sector (nombre en el programa)", "Descripción CIIU 4.0"],
               [13, 30, 80])
    for codigo, (corto, largo) in SECTORES.items():
        hoja.append([codigo, corto, largo])

    # 4. Referencia_Verificacion
    hoja = libro.create_sheet("Referencia_Verificacion")
    encabezado(hoja, ["Consulta / indicador", "Valor esperado", "Cómo comprobarlo",
                      "Valor calculado en Excel (fórmula)", "¿Coincide?"], [34, 22, 46, 30, 12])
    for nombre, valor, como, formula in ref:
        fila = hoja.max_row + 1
        hoja.append([nombre, valor, como, formula or None,
                     f'=IF(ABS(B{fila}-D{fila})<0.005,"Sí","No")' if formula else None])
        if isinstance(valor, float):
            hoja.cell(fila, 2).number_format = "#,##0.00"
            hoja.cell(fila, 4).number_format = "#,##0.00"

    # 5. Fuente_SRI (filas originales, sin cambios)
    hoja = libro.create_sheet("Fuente_SRI")
    columnas = list(filas_fuente[0].keys())
    encabezado(hoja, columnas, [7, 5, 10, 13, 14] + [18] * (len(columnas) - 5))
    for fila in filas_fuente:
        valores = []
        for c in columnas:
            v = fila[c]
            valores.append(float(dec(v)) if c not in ("AÑO", "MES", "CODIGO_SECTOR_N1",
                                                      "PROVINCIA", "CANTON") else
                           (int(v) if c in ("AÑO", "MES") else v))
        hoja.append(valores)
    for fila in hoja.iter_rows(min_row=2, min_col=6, max_col=len(columnas)):
        for celda in fila:
            celda.number_format = "#,##0.00"

    # 6. LEEME
    hoja = libro.create_sheet("LEEME")
    hoja.column_dimensions["A"].width = 125
    lineas = [
        "Guía del archivo",
        f"1. Datos_Ventas: {len(registros)} registros REALES de ventas declaradas al SRI "
        "(enero a junio de 2026), por mes, cantón y sector.",
        "   Cada registro es el total mensual de un sector en un cantón; "
        "Ventas_Locales_USD = Total_Ventas_USD - Exportaciones_USD.",
        "2. Catalogo_Geografico: relación cantón-provincia de los 7 cantones usados.",
        "3. Sectores_CIIU: los 5 sectores económicos (CIIU 4.0, nivel 1).",
        "4. Referencia_Verificacion: valores esperados calculados desde Datos_Ventas "
        "con aritmética decimal; las columnas D y E lo recalculan con fórmulas de Excel.",
        "5. Fuente_SRI: las filas originales del SRI, sin modificar.",
        "Fuente: " + CITA,
        "Licencia de los datos: Creative Commons Atribución (CC BY).",
        "Archivo original: datos/fuente/sri_ventas_2026.csv (separador |, decimales con coma).",
        "Generado por python/extraer_sri.py.",
    ]
    for linea in lineas:
        hoja.append([linea])
    hoja["A1"].font = Font(bold=True, size=13, color="1F4E78")

    libro.save(EXCEL)
    recalcular(EXCEL)


def recalcular(ruta):
    """Guarda en el archivo los resultados de las fórmulas (si hay LibreOffice).
    Sin LibreOffice el Excel funciona igual: Excel las calcula al abrirlo."""
    import shutil
    import subprocess
    import tempfile
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([soffice, "--headless", "--calc", "--convert-to", "xlsx",
                        "--outdir", tmp, str(ruta)], capture_output=True, timeout=180)
        nuevo = Path(tmp) / ruta.name
        if nuevo.exists():
            shutil.copy(nuevo, ruta)


def main():
    filas = leer_fuente()
    registros = construir_registros(filas)
    ref = referencia(registros)
    escribir_excel(filas, registros, ref)
    print(f"Listo: {len(registros)} registros reales, {len(ref)} valores de referencia -> {EXCEL.name}")


if __name__ == "__main__":
    main()

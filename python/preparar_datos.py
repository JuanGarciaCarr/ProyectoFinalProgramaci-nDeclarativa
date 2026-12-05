"""
preparar_datos.py
-----------------
Convierte el Excel del proyecto (datos/PD4_Dataset_Ventas_y_Referencia.xlsx),
creado con extraer_sri.py a partir de los datos reales del SRI, en los
archivos que usan las dos implementaciones:

    datos/ventas.csv               -> lo lee Python
    datos/catalogo_geografico.csv  -> lo lee Python
    datos/referencia.csv           -> valores esperados (hoja Referencia_Verificacion)
    prolog/hechos_ventas.pl        -> hechos que carga Prolog

Así Prolog y Python trabajan exactamente con los mismos datos.
Solo hace falta ejecutarlo una vez (los archivos ya vienen generados).
Necesita openpyxl:  pip install openpyxl
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
EXCEL = RAIZ / "datos" / "PD4_Dataset_Ventas_y_Referencia.xlsx"


def atomo(texto):
    """Escribe un texto como átomo Prolog entre comillas simples."""
    return "'" + str(texto).replace("\\", "\\\\").replace("'", "\\'") + "'"


def escribir_hechos_prolog(ventas, catalogo, ruta):
    """Genera un archivo .pl con los hechos del catálogo y de las ventas.

    ventas   : lista de diccionarios (id, anio, mes, canton, provincia,
               sector, ventas_locales, exportaciones, total)
    catalogo : lista de pares (canton, provincia)
    """
    provincias = sorted({p for _, p in catalogo})
    sectores = sorted({v["sector"] for v in ventas})
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write("% Archivo generado por python/preparar_datos.py. No editar a mano.\n")
        f.write("% Fuente: PD4_Dataset_Ventas_y_Referencia.xlsx (datos reales del SRI,\n")
        f.write("% Ventas_Compras 2026, Portal de Datos Abiertos del Ecuador).\n\n")
        f.write(":- encoding(utf8).\n")
        f.write("% Los hechos son dinámicos para poder aprender (assertz/retract).\n")
        f.write("% 'incremental' avisa al tabling cuando estos hechos cambian.\n")
        f.write(":- dynamic pais/1 as incremental.\n")
        f.write(":- dynamic provincia_en/2 as incremental.\n")
        f.write(":- dynamic canton_en/2 as incremental.\n")
        f.write(":- dynamic sector/1 as incremental.\n")
        f.write(":- dynamic venta/8 as incremental.\n\n")
        f.write("% pais(Pais).\n")
        f.write("pais('Ecuador').\n\n")
        f.write("% provincia_en(Provincia, Pais).\n")
        for p in provincias:
            f.write(f"provincia_en({atomo(p)}, 'Ecuador').\n")
        f.write("\n% canton_en(Canton, Provincia)  (hoja Catalogo_Geografico).\n")
        for c, p in catalogo:
            f.write(f"canton_en({atomo(c)}, {atomo(p)}).\n")
        f.write("\n% sector(Sector)  (sector económico CIIU, nivel 1).\n")
        for s in sectores:
            f.write(f"sector({atomo(s)}).\n")
        f.write("\n% venta(Id, fecha(Anio,Mes), Canton, Provincia, Sector,"
                " VentasLocales, Exportaciones, Total).\n")
        f.write("% Cada hecho es el total mensual (USD) de un sector en un cantón.\n")
        for v in ventas:
            f.write(
                f"venta({v['id']}, fecha({int(v['anio'])},{int(v['mes'])}), "
                f"{atomo(v['canton'])}, {atomo(v['provincia'])}, {atomo(v['sector'])}, "
                f"{float(v['ventas_locales'])!r}, {float(v['exportaciones'])!r}, "
                f"{float(v['total'])!r}).\n"
            )


def leer_excel():
    import openpyxl  # solo se necesita en este paso

    libro = openpyxl.load_workbook(EXCEL, data_only=True)

    ventas = []
    for fila in libro["Datos_Ventas"].iter_rows(min_row=2, values_only=True):
        if fila[0] is None:
            continue
        # ID_Registro, Anio, Mes, Canton, Provincia, Codigo_CIIU, Sector,
        # Ventas_Locales_USD, Exportaciones_USD, Total_Ventas_USD
        ventas.append({
            "id": int(fila[0]),
            "anio": int(fila[1]),
            "mes": int(fila[2]),
            "canton": fila[3],
            "provincia": fila[4],
            "sector": fila[6],
            "ventas_locales": float(fila[7]),
            "exportaciones": float(fila[8]),
            "total": float(fila[9]),
        })

    catalogo = []
    for fila in libro["Catalogo_Geografico"].iter_rows(min_row=2, values_only=True):
        if fila[0]:
            catalogo.append((fila[0], fila[1]))

    referencia = []
    hoja = libro["Referencia_Verificacion"]
    for fila in hoja.iter_rows(min_row=2, values_only=True):
        nombre, valor = fila[0], fila[1]
        if nombre and valor is not None:
            referencia.append((nombre, valor))
    return ventas, catalogo, referencia


def main():
    ventas, catalogo, referencia = leer_excel()
    campos = ["id", "anio", "mes", "canton", "provincia", "sector",
              "ventas_locales", "exportaciones", "total"]
    with open(RAIZ / "datos" / "ventas.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(ventas)
    with open(RAIZ / "datos" / "catalogo_geografico.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["canton", "provincia"])
        w.writerows(catalogo)
    with open(RAIZ / "datos" / "referencia.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["indicador", "valor_esperado"])
        w.writerows(referencia)
    escribir_hechos_prolog(ventas, catalogo, RAIZ / "prolog" / "hechos_ventas.pl")
    print(f"Listo: {len(ventas)} registros, {len(catalogo)} cantones, "
          f"{len(referencia)} valores de referencia.")


if __name__ == "__main__":
    main()

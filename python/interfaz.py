"""
interfaz.py
-----------
Interfaz gráfica sencilla (Tkinter + ttk, incluido en Python).

La interfaz NO calcula nada: solo envía consultas a Prolog (y, en la
pestaña de comparación, también a la versión Python) y muestra lo que
responden.

Ejecutar desde la carpeta python/:
    python interfaz.py
"""
import csv
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont
from tkinter import messagebox, ttk

import comparacion
import conexion_prolog as prolog
import ventas_python as python

RAIZ = Path(__file__).resolve().parent.parent

# Paleta: azul, blanco y grises claros
AZUL = "#1f5fa8"
AZUL_CLARO = "#e8f0fb"
FONDO = "#f4f6f9"
BLANCO = "#ffffff"
GRIS = "#6b7280"
BORDE = "#d9dee6"
VERDE_FONDO = "#e6f4ea"
ROJO_FONDO = "#fdecea"
VERDE = "#1e7b34"
ROJO = "#b3261e"

# (texto en pantalla, regla, tipo de parámetro, explicación, consulta Prolog)
REGLAS = [
    ("R1 · Provincia de un cantón", "provincia_de", "canton",
     "Devuelve la provincia a la que pertenece un cantón.", "provincia_de({p}, Provincia)"),
    ("R1 · Cantones de una provincia (inversa)", "cantones_de", "provincia",
     "La misma regla R1 usada al revés: Prolog busca todos los cantones por backtracking.",
     "provincia_de(Canton, {p})"),
    ("R2 · Jerarquía (cantón → provincia → país)", "dentro_de", "canton",
     "Regla recursiva: sube por la jerarquía geográfica hasta el país.",
     "camino_hacia_arriba(canton({p}), Camino)"),
    ("R3 · Ventas por cantón", "ventas_canton", "canton",
     "Suma el total de las ventas de un cantón (USD).", "ventas_canton({p}, Total)"),
    ("R4 · Ventas por provincia", "ventas_provincia", "provincia",
     "Una venta de un cantón también cuenta para su provincia (usa la jerarquía).",
     "ventas_provincia({p}, Total)"),
    ("R5 · Ventas por sector", "ventas_sector", "sector",
     "Suma el total vendido por un sector económico (CIIU).", "ventas_sector({p}, Total)"),
    ("R6 · Total general", "total_general", None,
     "Número de registros y suma de todas las ventas.", "total_general(Total)"),
    ("R7 · Promedio por registro", "promedio_venta", None,
     "Total general dividido para el número de registros.", "promedio_venta(Promedio)"),
    ("R8 · Registros con exportaciones", "meses_con_exportaciones", "sector",
     "Cuántos registros (cantón-mes) del sector tuvieron exportaciones.",
     "meses_con_exportaciones({p}, N)"),
    ("R9 · Exportaciones por sector", "exportaciones_sector", "sector",
     "Suma de la columna Exportaciones para un sector.", "exportaciones_sector({p}, Total)"),
    ("R10 · Ventas por mes", "ventas_mes", "mes",
     "Suma de ventas de un mes (formato AAAA-MM).", "ventas_mes({p}, Total)"),
    ("R11 · Ventas por sector y provincia", "ventas_sector_provincia", "sector",
     "Total de un sector en cada provincia.",
     "ventas_sector_provincia({p}, Provincia, Total)"),
    ("R12 · Registros mayores a un valor", "ventas_mayores_a", "numero",
     "Lista los Id de los registros cuyo total supera el valor.", "ventas_mayores_a({p}, Ids)"),
    ("R12 · Registros menores a un valor", "ventas_menores_a", "numero",
     "Lista los Id de los registros cuyo total es menor al valor.", "ventas_menores_a({p}, Ids)"),
    ("R13 · Sector con mayores ventas", "sector_mayor_venta", None,
     "Recorre la lista de sectores y se queda con el mayor.",
     "sector_mayor_venta(Sector, Total)"),
    ("R14 · Sector con menores ventas", "sector_menor_venta", None,
     "Recorre la lista de sectores y se queda con el menor.",
     "sector_menor_venta(Sector, Total)"),
    ("R15 · Cantón líder de cada provincia", "canton_lider", "provincia",
     "Cantón con más ventas dentro de la provincia.", "canton_lider({p}, Canton, Total)"),
]
TODOS = "(todos)"


def miles(texto):
    """'36758282344.33' -> '36,758,282,344.33' (para leer cifras grandes)."""
    try:
        return f"{float(texto):,.2f}"
    except (TypeError, ValueError):
        return texto


def elegir_fuente(root):
    disponibles = set(tkfont.families(root))
    for nombre in ("Segoe UI", "Helvetica Neue", "Ubuntu", "DejaVu Sans", "Arial"):
        if nombre in disponibles:
            return nombre
    return "TkDefaultFont"


class Aplicacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PD4 · Prolog vs Python · Reglas de ventas")
        self.geometry("1120x720")
        self.minsize(960, 620)
        self.configure(bg=FONDO)
        self.fuente = elegir_fuente(self)
        self._estilos()
        self.catalogos = {"canton": [], "provincia": [], "sector": [], "mes": [],
                          "numero": ["3000000000", "1000000000", "500000", "120000"]}

        cabecera = tk.Frame(self, bg=AZUL, height=64)
        cabecera.pack(fill="x")
        tk.Label(cabecera, text="Prolog frente a Python: el mismo problema con dos paradigmas",
                 bg=AZUL, fg=BLANCO, font=(self.fuente, 15, "bold")).pack(
            side="left", padx=20, pady=14)
        tk.Label(cabecera, text="PD4 · ICC505 · Universidad del Azuay", bg=AZUL,
                 fg="#cfe0f5", font=(self.fuente, 10)).pack(side="right", padx=20)

        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(fill="both", expand=True, padx=14, pady=12)
        self.tab_inicio = self._nueva_pestana("Inicio")
        self.tab_datos = self._nueva_pestana("Datos de ventas")
        self.tab_consultas = self._nueva_pestana("Consultas")
        self.tab_comparar = self._nueva_pestana("Prolog vs Python")
        self.tab_aprender = self._nueva_pestana("Aprendizaje")
        self.tab_rend = self._nueva_pestana("Rendimiento")
        self.tab_acerca = self._nueva_pestana("Acerca de")

        self.estado = tk.StringVar(value="Listo.")
        tk.Label(self, textvariable=self.estado, bg=FONDO, fg=GRIS, anchor="w",
                 font=(self.fuente, 9)).pack(fill="x", padx=16, pady=(0, 6))

        self._construir_inicio()
        self._construir_datos()
        self._construir_consultas()
        self._construir_comparacion()
        self._construir_aprendizaje()
        self._construir_rendimiento()
        self._construir_acerca()
        self.after(100, self.actualizar_todo)

    # ---------------------------------------------------------- estilos
    def _estilos(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        f = self.fuente
        s.configure(".", font=(f, 10), background=FONDO)
        s.configure("TNotebook", background=FONDO, borderwidth=0)
        s.configure("TNotebook.Tab", padding=(16, 8), font=(f, 10), background="#e3e7ee",
                    foreground="#333333", borderwidth=0)
        s.map("TNotebook.Tab", background=[("selected", BLANCO)],
              foreground=[("selected", AZUL)])
        s.configure("TFrame", background=FONDO)
        s.configure("Panel.TFrame", background=BLANCO)
        s.configure("TLabel", background=FONDO, foreground="#222222")
        s.configure("Panel.TLabel", background=BLANCO)
        s.configure("Titulo.TLabel", font=(f, 14, "bold"), foreground=AZUL)
        s.configure("Sub.TLabel", foreground=GRIS)
        s.configure("Accent.TButton", font=(f, 10, "bold"), background=AZUL,
                    foreground=BLANCO, padding=(14, 7), borderwidth=0)
        s.map("Accent.TButton", background=[("active", "#174a85")])
        s.configure("TButton", padding=(12, 6))
        s.configure("Treeview", rowheight=26, font=(f, 10), background=BLANCO,
                    fieldbackground=BLANCO, bordercolor=BORDE)
        s.configure("Treeview.Heading", font=(f, 10, "bold"), background=AZUL_CLARO,
                    foreground=AZUL, relief="flat")
        s.configure("TCombobox", padding=4)
        s.configure("TEntry", padding=4)

    def _nueva_pestana(self, texto):
        marco = ttk.Frame(self.pestanas, padding=18)
        self.pestanas.add(marco, text=texto)
        return marco

    def _tabla(self, padre, columnas, anchos, alto=12):
        marco = ttk.Frame(padre)
        tabla = ttk.Treeview(marco, columns=columnas, show="headings", height=alto)
        for col, ancho in zip(columnas, anchos):
            tabla.heading(col, text=col)
            tabla.column(col, width=ancho, anchor="w")
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        tabla.tag_configure("ok", background=VERDE_FONDO)
        tabla.tag_configure("mal", background=ROJO_FONDO)
        tabla.tag_configure("par", background="#f8fafc")
        return marco, tabla

    def _tarjeta(self, padre, titulo):
        tarjeta = tk.Frame(padre, bg=BLANCO, highlightbackground=BORDE, highlightthickness=1)
        tk.Label(tarjeta, text=titulo, bg=BLANCO, fg=GRIS, font=(self.fuente, 10)).pack(
            anchor="w", padx=16, pady=(14, 0))
        valor = tk.Label(tarjeta, text="…", bg=BLANCO, fg=AZUL, font=(self.fuente, 22, "bold"))
        valor.pack(anchor="w", padx=16, pady=(2, 14))
        return tarjeta, valor

    def _prolog(self, funcion, *args):
        """Llama a Prolog mostrando un mensaje claro si algo falla."""
        try:
            return funcion(*args)
        except FileNotFoundError as e:
            messagebox.showerror("SWI-Prolog no encontrado", str(e))
        except Exception as e:  # noqa: BLE001 - mostrar cualquier error al usuario
            messagebox.showerror("Error en Prolog", str(e))
        return None

    # ---------------------------------------------------------- Inicio
    def _construir_inicio(self):
        t = self.tab_inicio
        ttk.Label(t, text="¿Qué muestra este proyecto?", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(t, wraplength=1000, justify="left", text=(
            "Se resuelven 15 reglas sobre datos reales de ventas del SRI (enero a junio de "
            "2026: mes, cantón, provincia, sector económico, ventas locales y exportaciones) "
            "de dos formas: en SWI-Prolog, describiendo QUÉ se quiere "
            "con hechos y reglas, y en Python, indicando CÓMO calcularlo con bucles. "
            "Luego se comprueba que ambas versiones den lo mismo y se mide cuál es más rápida."
        )).pack(anchor="w", pady=(6, 18))

        fila = ttk.Frame(t)
        fila.pack(fill="x")
        self.tarjetas = {}
        for i, (clave, titulo) in enumerate([("registros", "Registros (cantón-sector-mes)"),
                                             ("total", "Total vendido (USD)"),
                                             ("promedio", "Promedio por registro (USD)"),
                                             ("top", "Sector con más ventas")]):
            tarjeta, valor = self._tarjeta(fila, titulo)
            tarjeta.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 12, 0))
            fila.columnconfigure(i, weight=1)
            self.tarjetas[clave] = valor
        ttk.Label(t, text="Valores calculados en vivo por Prolog (reglas R6, R7 y R13).",
                  style="Sub.TLabel").pack(anchor="w", pady=(8, 18))

        ttk.Label(t, text="Cómo usarla", style="Titulo.TLabel").pack(anchor="w")
        pasos = ("1. «Datos de ventas»: los 210 registros reales del SRI (Excel).\n"
                 "2. «Consultas»: elija una regla y un valor, y Prolog responde.\n"
                 "3. «Prolog vs Python»: la misma consulta en ambos lenguajes.\n"
                 "4. «Aprendizaje»: enseñe un cantón o un registro nuevo; se guarda en archivo.\n"
                 "5. «Rendimiento»: tiempos medidos con datasets de distinto tamaño.")
        ttk.Label(t, text=pasos, justify="left").pack(anchor="w", pady=(6, 0))

    def actualizar_inicio(self):
        r6 = dict(self._prolog(prolog.responder, "total_general") or [])
        r7 = dict(self._prolog(prolog.responder, "promedio_venta") or [])
        r13 = dict(self._prolog(prolog.responder, "sector_mayor_venta") or [])
        self.tarjetas["registros"].config(text=r6.get("numero_de_registros", "-"))
        self.tarjetas["total"].config(text=miles(r6.get("total_usd", "-")))
        self.tarjetas["promedio"].config(text=miles(r7.get("promedio", "-")))
        self.tarjetas["top"].config(text=f"{r13.get('sector', '-')}")

    # ---------------------------------------------------------- Datos
    def _construir_datos(self):
        t = self.tab_datos
        ttk.Label(t, text="Registros de ventas", style="Titulo.TLabel").pack(anchor="w")
        self.info_datos = ttk.Label(t, style="Sub.TLabel")
        self.info_datos.pack(anchor="w", pady=(2, 10))
        cols = ("Id", "Mes", "Cantón", "Provincia", "Sector", "Ventas locales (USD)",
                "Exportaciones (USD)", "Total (USD)")
        marco, self.tabla_datos = self._tabla(t, cols, (50, 80, 100, 100, 110, 160, 150, 160), 18)
        marco.pack(fill="both", expand=True)

    def actualizar_datos(self):
        python.cargar_datos()
        self.tabla_datos.delete(*self.tabla_datos.get_children())
        aprendidas = {v["id"] for v in python.APRENDIDO["ventas"]}
        for i, v in enumerate(python.VENTAS):
            etiqueta = "ok" if v["id"] in aprendidas else ("par" if i % 2 else "")
            self.tabla_datos.insert("", "end", tags=(etiqueta,), values=(
                v["id"], f"{v['anio']}-{v['mes']:02d}", v["canton"],
                v["provincia"], v["sector"], f"{v['locales']:,.2f}",
                f"{v['exportaciones']:,.2f}", f"{v['total']:,.2f}"))
        extra = f" + {len(aprendidas)} aprendidos (en verde)" if aprendidas else ""
        self.info_datos.config(text=f"{len(python.VENTAS) - len(aprendidas)} registros reales "
                                    f"del SRI, enero-junio 2026 (hoja Datos_Ventas){extra}.")

    # ---------------------------------------------------------- selector de regla
    def _selector(self, padre, al_cambiar=None):
        fila = ttk.Frame(padre)
        ttk.Label(fila, text="Regla:").grid(row=0, column=0, sticky="w")
        regla = ttk.Combobox(fila, state="readonly", width=44,
                             values=[r[0] for r in REGLAS])
        regla.grid(row=0, column=1, padx=(6, 16))
        ttk.Label(fila, text="Valor:").grid(row=0, column=2, sticky="w")
        valor = ttk.Combobox(fila, width=22)
        valor.grid(row=0, column=3, padx=(6, 16))

        def cambiar(_evento=None):
            _, _, tipo, _, _ = REGLAS[regla.current()]
            if tipo is None:
                valor.config(values=[], state="disabled")
                valor.set("")
            else:
                opciones = self.catalogos[tipo]
                if tipo != "numero":
                    opciones = [TODOS] + opciones
                valor.config(values=opciones, state="normal")
                valor.set(opciones[1] if tipo != "numero" and len(opciones) > 1 else opciones[0])
            if al_cambiar:
                al_cambiar()

        regla.bind("<<ComboboxSelected>>", cambiar)
        regla.current(3)
        return fila, regla, valor, cambiar

    def _parametro(self, regla_cb, valor_cb):
        texto, nombre, tipo, explicacion, plantilla = REGLAS[regla_cb.current()]
        v = valor_cb.get().strip()
        if tipo is None or v in ("", TODOS):
            return nombre, None, plantilla
        if tipo == "numero":
            try:
                return nombre, float(v) if "." in v else int(v), plantilla
            except ValueError:
                messagebox.showwarning("Valor no válido",
                                       "Escriba un número, por ejemplo 3000000000.")
                return None
        return nombre, v, plantilla

    # ---------------------------------------------------------- Consultas
    def _construir_consultas(self):
        t = self.tab_consultas
        ttk.Label(t, text="Consultar las reglas en Prolog", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(t, text="Elija una regla y un valor. «(todos)» recorre todos los valores "
                          "(backtracking).", style="Sub.TLabel").pack(anchor="w", pady=(2, 12))
        fila, self.c_regla, self.c_valor, self.c_cambiar = self._selector(
            t, al_cambiar=self._explicar)
        fila.pack(anchor="w")
        ttk.Button(fila, text="Consultar en Prolog", style="Accent.TButton",
                   command=self.consultar).grid(row=0, column=4)

        caja = tk.Frame(t, bg=AZUL_CLARO)
        caja.pack(fill="x", pady=14)
        self.c_explicacion = tk.Label(caja, bg=AZUL_CLARO, fg="#1b3a63", justify="left",
                                      anchor="w", font=(self.fuente, 10))
        self.c_explicacion.pack(fill="x", padx=12, pady=(10, 2))
        self.c_consulta = tk.Label(caja, bg=AZUL_CLARO, fg=AZUL, anchor="w",
                                   font=("Courier New", 11, "bold"))
        self.c_consulta.pack(fill="x", padx=12, pady=(0, 10))

        marco, self.c_tabla = self._tabla(t, ("Clave", "Resultado"), (300, 600), 12)
        marco.pack(fill="both", expand=True)
        self.c_cambiar()

    def _explicar(self):
        texto, nombre, tipo, explicacion, plantilla = REGLAS[self.c_regla.current()]
        self.c_explicacion.config(text=explicacion)
        v = self.c_valor.get().strip()
        if tipo is None:
            p = ""
        elif v in ("", TODOS):
            p = "X"
        elif tipo == "numero":
            p = v
        elif tipo == "mes":
            p = v.replace("-0", "-") if "-" in v else v
        else:
            p = f"'{v}'"
        self.c_consulta.config(text="?- " + plantilla.format(p=p) + ".")

    def consultar(self):
        datos = self._parametro(self.c_regla, self.c_valor)
        if not datos:
            return
        nombre, param, _ = datos
        self._explicar()
        self.estado.set("Consultando a SWI-Prolog…")
        self.update_idletasks()
        filas = self._prolog(prolog.responder, nombre, param)
        self.c_tabla.delete(*self.c_tabla.get_children())
        if filas is None:
            return
        if not filas:
            self.c_tabla.insert("", "end", tags=("mal",), values=(
                str(param), "Sin resultados: el valor no existe en la base de conocimiento"))
        for i, (k, v) in enumerate(filas):
            self.c_tabla.insert("", "end", values=(k, v), tags=("par",) if i % 2 else ())
        self.estado.set(f"Prolog devolvió {len(filas)} respuesta(s).")

    # ---------------------------------------------------------- Comparación
    def _construir_comparacion(self):
        t = self.tab_comparar
        ttk.Label(t, text="La misma consulta en Prolog y en Python",
                  style="Titulo.TLabel").pack(anchor="w")
        fila, self.k_regla, self.k_valor, self.k_cambiar = self._selector(t)
        fila.pack(anchor="w", pady=(10, 0))
        self.k_cambiar()
        ttk.Button(fila, text="Comparar consulta", style="Accent.TButton",
                   command=self.comparar_una).grid(row=0, column=4)

        botones = ttk.Frame(t)
        botones.pack(anchor="w", pady=(10, 0))
        ttk.Button(botones, text="Comparar las 15 reglas",
                   command=self.comparar_todas).pack(side="left")
        ttk.Button(botones, text="Verificar con la hoja de referencia del Excel",
                   command=self.verificar_excel).pack(side="left", padx=10)

        self.k_resumen = tk.Label(t, text="", bg=FONDO, font=(self.fuente, 13, "bold"),
                                  anchor="w")
        self.k_resumen.pack(fill="x", pady=(12, 8))
        marco, self.k_tabla = self._tabla(t, ("Regla / Clave", "Prolog", "Python", "¿Coincide?"),
                                          (300, 260, 260, 110), 13)
        marco.pack(fill="both", expand=True)

    def _mostrar_comparacion(self, filas, titulo):
        self.k_tabla.delete(*self.k_tabla.get_children())
        ok = 0
        for clave, vp, vy, coincide in filas:
            ok += coincide
            self.k_tabla.insert("", "end", tags=("ok" if coincide else "mal",),
                                values=(clave, vp, vy, "✔ Sí" if coincide else "✘ No"))
        todo_bien = ok == len(filas)
        self.k_resumen.config(
            text=f"{'✔' if todo_bien else '✘'} {titulo}: {ok} de {len(filas)} coinciden",
            fg=VERDE if todo_bien else ROJO)

    def comparar_una(self):
        datos = self._parametro(self.k_regla, self.k_valor)
        if not datos:
            return
        nombre, param, _ = datos
        python.cargar_datos()
        res_pl = self._prolog(prolog.responder, nombre, param)
        if res_pl is None:
            return
        try:
            res_py = python.responder(nombre, param)
        except ValueError:
            res_py = []
        claves = [k for k, _ in res_pl] + [k for k, _ in res_py if k not in dict(res_pl)]
        dpl, dpy = dict(res_pl), dict(res_py)
        filas = [(k, dpl.get(k, "(sin respuesta)"), dpy.get(k, "(sin respuesta)"),
                  dpl.get(k) == dpy.get(k)) for k in claves]
        if not filas:
            filas = [(str(param), "sin resultados", "sin resultados", True)]
        self._mostrar_comparacion(filas, REGLAS[self.k_regla.current()][0])

    def comparar_todas(self):
        self.estado.set("Ejecutando las 15 reglas en ambos lenguajes…")
        self.update_idletasks()
        filas = self._prolog(comparacion.comparar_todo)
        if filas is None:
            return
        comparacion.guardar_csv("comparacion.csv",
                                ["regla", "clave", "prolog", "python", "coincide"], filas)
        self._mostrar_comparacion([(f"{r} · {c}", vp, vy, ok) for r, c, vp, vy, ok in filas],
                                  "Las 15 reglas")
        self.estado.set("Resultado guardado en resultados/comparacion.csv")

    def verificar_excel(self):
        filas = self._prolog(comparacion.verificar_referencia)
        if filas is None:
            return
        self._mostrar_comparacion(
            [(f"{ind}  (Excel: {esp})", vp, vy, ok) for ind, esp, vp, vy, ok in filas],
            "Hoja Referencia_Verificacion")
        if not all(f[4] for f in filas):
            self.estado.set("Hay registros aprendidos: la referencia del Excel solo vale "
                            "para los 210 registros originales.")

    # ---------------------------------------------------------- Aprendizaje
    def _construir_aprendizaje(self):
        t = self.tab_aprender
        ttk.Label(t, text="Enseñar conocimiento nuevo", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(t, text="Lo aprendido se agrega con assertz/1, se borra con retract/1 y se "
                          "guarda en prolog/conocimiento_aprendido.pl (Python lo guarda en "
                          "datos/aprendido_python.json).", style="Sub.TLabel",
                  wraplength=1000).pack(anchor="w", pady=(2, 12))

        formularios = ttk.Frame(t)
        formularios.pack(fill="x")
        self.campos = {}

        def formulario(columna, titulo, campos, boton, accion):
            panel = tk.Frame(formularios, bg=BLANCO, highlightbackground=BORDE,
                             highlightthickness=1)
            panel.grid(row=0, column=columna, sticky="nsew", padx=(0 if columna == 0 else 12, 0))
            formularios.columnconfigure(columna, weight=1)
            tk.Label(panel, text=titulo, bg=BLANCO, fg=AZUL,
                     font=(self.fuente, 11, "bold")).pack(anchor="w", padx=14, pady=(12, 6))
            for etiqueta, clave, defecto in campos:
                fila = tk.Frame(panel, bg=BLANCO)
                fila.pack(fill="x", padx=14, pady=2)
                tk.Label(fila, text=etiqueta, bg=BLANCO, width=17, anchor="w").pack(side="left")
                e = ttk.Entry(fila, width=16)
                e.insert(0, defecto)
                e.pack(side="left", fill="x", expand=True)
                self.campos[clave] = e
            ttk.Button(panel, text=boton, style="Accent.TButton", command=accion).pack(
                anchor="w", padx=14, pady=(8, 14))

        formulario(0, "Nuevo cantón", [("Cantón", "canton", "Azogues"),
                                        ("Provincia", "provincia", "Cañar")],
                   "Enseñar cantón", self.aprender_canton)
        formulario(1, "Nuevo registro de ventas", [("Mes AAAA-MM", "fecha", "2026-06"),
                                                    ("Cantón", "v_canton", "Azogues"),
                                                    ("Sector", "sector", "Comercio"),
                                                    ("Ventas locales USD", "locales", "250000"),
                                                    ("Exportaciones USD", "exportaciones", "0")],
                   "Enseñar registro", self.aprender_venta)
        formulario(2, "Olvidar", [("Id del registro", "id", "211")],
                   "Borrar registro aprendido", self.olvidar_venta)

        abajo = ttk.Frame(t)
        abajo.pack(fill="both", expand=True, pady=(14, 0))
        izquierda = ttk.Frame(abajo)
        izquierda.pack(side="left", fill="both", expand=True)
        ttk.Label(izquierda, text="Respuestas de Prolog y Python").pack(anchor="w")
        self.bitacora = tk.Text(izquierda, height=8, font=("Courier New", 10), bg=BLANCO,
                                relief="flat", highlightbackground=BORDE, highlightthickness=1)
        self.bitacora.pack(fill="both", expand=True, pady=(4, 0))
        derecha = ttk.Frame(abajo)
        derecha.pack(side="left", fill="both", expand=True, padx=(12, 0))
        cab = ttk.Frame(derecha)
        cab.pack(fill="x")
        ttk.Label(cab, text="Archivo conocimiento_aprendido.pl").pack(side="left")
        ttk.Button(cab, text="Olvidar todo", command=self.olvidar_todo).pack(side="right")
        self.archivo_pl = tk.Text(derecha, height=8, font=("Courier New", 9), bg="#fbfbfd", wrap="none",
                                  relief="flat", highlightbackground=BORDE, highlightthickness=1)
        self.archivo_pl.pack(fill="both", expand=True, pady=(4, 0))

    def _registrar(self, respuesta_pl, respuesta_py):
        for origen, texto in (("Prolog", respuesta_pl), ("Python", respuesta_py)):
            self.bitacora.insert("end", f"[{origen}] {texto.replace('|', ': ', 1)}\n")
        self.bitacora.see("end")
        self.actualizar_todo()

    def aprender_canton(self):
        c = self.campos["canton"].get().strip()
        p = self.campos["provincia"].get().strip()
        if not c or not p:
            return
        r = self._prolog(prolog.ejecutar, f"aprender_canton({prolog.atomo(c)}, {prolog.atomo(p)})")
        if r is not None:
            self._registrar(r[0], python.aprender_canton(c, p))

    def aprender_venta(self):
        try:
            a, m = (int(x) for x in self.campos["fecha"].get().split("-"))
            locales = float(self.campos["locales"].get())
            exportaciones = float(self.campos["exportaciones"].get())
        except ValueError:
            messagebox.showwarning("Datos no válidos",
                                   "Revise el mes (AAAA-MM), las ventas locales y las "
                                   "exportaciones.")
            return
        c = self.campos["v_canton"].get().strip()
        sr = self.campos["sector"].get().strip()
        objetivo = (f"aprender_venta(fecha({a},{m}), {prolog.atomo(c)}, "
                    f"{prolog.atomo(sr)}, {locales!r}, {exportaciones!r})")
        r = self._prolog(prolog.ejecutar, objetivo)
        if r is not None:
            self._registrar(r[0], python.aprender_venta(a, m, c, sr, locales, exportaciones))

    def olvidar_venta(self):
        try:
            i = int(self.campos["id"].get())
        except ValueError:
            return
        r = self._prolog(prolog.ejecutar, f"olvidar_venta({i})")
        if r is not None:
            self._registrar(r[0], python.olvidar_venta(i))

    def olvidar_todo(self):
        if not messagebox.askyesno("Olvidar todo",
                                   "¿Borrar todo lo aprendido y volver a los datos del Excel?"):
            return
        r = self._prolog(prolog.ejecutar, "olvidar_todo")
        if r is not None:
            self._registrar(r[0], python.olvidar_todo())

    def actualizar_aprendizaje(self):
        ruta = RAIZ / "prolog" / "conocimiento_aprendido.pl"
        texto = ruta.read_text(encoding="utf-8") if ruta.exists() else "(vacío)"
        self.archivo_pl.delete("1.0", "end")
        self.archivo_pl.insert("1.0", texto)

    # ---------------------------------------------------------- Rendimiento
    def _construir_rendimiento(self):
        t = self.tab_rend
        cab = ttk.Frame(t)
        cab.pack(fill="x")
        ttk.Label(cab, text="Tiempos de ejecución medidos", style="Titulo.TLabel").pack(
            side="left")
        ttk.Button(cab, text="Ejecutar benchmark rápido", style="Accent.TButton",
                   command=self.ejecutar_benchmark).pack(side="right")
        self.r_info = ttk.Label(t, style="Sub.TLabel")
        self.r_info.pack(anchor="w", pady=(2, 10))
        marco, self.r_tabla = self._tabla(
            t, ("Registros", "Prolog sin tabling (ms)", "Prolog con tabling (ms)",
                "Python (ms)", "¿Coinciden?"), (120, 200, 200, 160, 120), 4)
        marco.pack(fill="x")
        self.r_imagen = tk.Label(t, bg=FONDO)
        self.r_imagen.pack(pady=(10, 0))

    def actualizar_rendimiento(self):
        self.r_tabla.delete(*self.r_tabla.get_children())
        # Se muestra el benchmark más reciente (completo o rápido)
        candidatos = [(RAIZ / "resultados" / f"benchmark{s}.csv", s) for s in ("", "_rapido")]
        candidatos = [c for c in candidatos if c[0].exists()]
        candidatos.sort(key=lambda c: c[0].stat().st_mtime, reverse=True)
        ruta, sufijo = candidatos[0] if candidatos else (Path("no_existe"), "")
        tipo = "rápido (python benchmark.py --rapido)" if sufijo else "completo (python benchmark.py)"
        self.r_info.config(text="Tiempo de ejecutar 5 veces las 15 reglas (mediana de 3 "
                                f"mediciones). Se muestra el benchmark {tipo}.")
        if ruta.exists():
            with open(ruta, encoding="utf-8") as f:
                for fila in csv.DictReader(f):
                    self.r_tabla.insert("", "end", values=(
                        f"{int(fila['registros']):,}".replace(",", " "),
                        fila["prolog_sin_tabling_ms"], fila["prolog_con_tabling_ms"],
                        fila["python_ms"], fila["coinciden"]))
        imagen = RAIZ / "resultados" / f"grafica_rendimiento{sufijo}.png"
        if imagen.exists():
            foto = tk.PhotoImage(file=str(imagen))
            factor = max(1, round(foto.width() / 620))
            self.foto = foto.subsample(factor, factor)
            self.r_imagen.config(image=self.foto, text="")
        else:
            self.r_imagen.config(text="Aún no hay gráfica. Ejecute el benchmark.")

    def ejecutar_benchmark(self):
        self.estado.set("Ejecutando benchmark rápido (puede tardar unos segundos)…")

        def tarea():
            subprocess.run([sys.executable, str(Path(__file__).parent / "benchmark.py"),
                            "--rapido"], cwd=str(Path(__file__).parent))
            self.after(0, lambda: (self.actualizar_rendimiento(),
                                   self.estado.set("Benchmark terminado.")))

        threading.Thread(target=tarea, daemon=True).start()

    # ---------------------------------------------------------- Acerca de
    def _construir_acerca(self):
        t = self.tab_acerca
        ttk.Label(t, text="Acerca del proyecto", style="Titulo.TLabel").pack(anchor="w")
        texto = (
            "Tema PD4 del proyecto final integrador de Programación Declarativa (ICC505), "
            "Universidad del Azuay.\n\n"
            "Objetivo: resolver las mismas 15 reglas de ventas con dos paradigmas y comparar "
            "qué tan fácil es escribirlas y mantenerlas, y qué tan rápido corren.\n\n"
            "• Solución evaluada: SWI-Prolog (prolog/ventas_prolog.pl). Hechos, reglas, "
            "unificación, backtracking, recursividad, tabling y aprendizaje persistente.\n"
            "• Línea base: Python 3 imperativo (python/ventas_python.py).\n"
            "• Interfaz: Tkinter. Solo envía consultas y muestra las respuestas; "
            "no calcula ninguna regla.\n\n"
            "Datos reales: Servicio de Rentas Internas (SRI), conjunto Ventas_Compras 2026 del "
            "Portal de Datos Abiertos del Ecuador (licencia CC BY). Se usan 210 registros: "
            "ventas mensuales de enero a junio de 2026 de 5 sectores en 7 cantones de Azuay, "
            "Loja y Pichincha (datos/PD4_Dataset_Ventas_y_Referencia.xlsx)."
        )
        ttk.Label(t, text=texto, justify="left", wraplength=950).pack(anchor="w", pady=10)

    # ---------------------------------------------------------- general
    def actualizar_catalogos(self):
        for tipo, regla in (("canton", "provincia_de"), ("provincia", "ventas_provincia"),
                            ("sector", "ventas_sector"), ("mes", "ventas_mes")):
            filas = self._prolog(prolog.responder, regla) or []
            self.catalogos[tipo] = [k for k, _ in filas]
        self.c_cambiar()
        self.k_cambiar()

    def actualizar_todo(self):
        self.config(cursor="watch")
        self.update_idletasks()
        self.actualizar_catalogos()
        self.actualizar_inicio()
        self.actualizar_datos()
        self.actualizar_aprendizaje()
        self.actualizar_rendimiento()
        self.config(cursor="")


if __name__ == "__main__":
    Aplicacion().mainloop()

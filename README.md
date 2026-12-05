# PD4 · Prolog frente a un enfoque imperativo: el mismo problema con dos paradigmas

Proyecto final integrador · Programación Declarativa (ICC505) · Universidad del Azuay.

Se resuelven **15 reglas sobre datos reales de ventas del SRI** dos veces:

- **SWI-Prolog** (solución evaluada): hechos, reglas, unificación, backtracking,
  recursividad, tabling y aprendizaje persistente.
- **Python 3** (línea base imperativa): las mismas reglas con listas y bucles `for`.

Después se comprueba que ambas versiones den lo mismo, se validan contra la hoja de
referencia del Excel y se mide el tiempo con datasets cada vez más grandes.

## Datos (reales)

Servicio de Rentas Internas (SRI). (2026). *Ventas_Compras 2026: sri_ventas_2026*
[Conjunto de datos]. Portal de Datos Abiertos del Ecuador. Licencia CC BY.
https://www.datosabiertos.gob.ec/dataset/?organization=sri-servicio-de-rentas-internas&tags=ventas

- El archivo original está en `datos/fuente/sri_ventas_2026.csv` (separador `|`, decimales
  con coma): ventas declaradas por mes, provincia, cantón y sector económico (CIIU nivel 1),
  enero a junio de 2026, 25 339 filas.
- Selección del proyecto: 7 cantones (Cuenca, Gualaceo, Paute · Azuay; Loja, Catamayo · Loja;
  Quito, Cayambe · Pichincha) × 5 sectores (A Agricultura, C Manufactura, F Construcción,
  G Comercio, I Alojamiento y comidas) × 6 meses = **210 registros**.
- Cada registro es el total mensual (USD) de un sector en un cantón. No se cambia ningún valor;
  solo se calcula `ventas locales = TOTAL_VENTAS − EXPORTACIONES`.
- Comprobación de la fuente: en el archivo completo, el total nacional del semestre
  (USD 138 388,6 millones) y el de Pichincha (USD 51 672,5 millones) coinciden con las cifras
  del SRI publicadas en la prensa (Primicias, julio de 2026).
- La copia del CSV se obtuvo del repositorio público https://github.com/Jguea24/api_ventas_sri
  (mismo formato y valores que el recurso del portal; SHA-256 en `datos/fuente/LEAME.txt`).

## Estructura

```
PD4_Proyecto/
├── datos/
│   ├── fuente/sri_ventas_2026.csv             archivo original del SRI (sin cambios)
│   ├── PD4_Dataset_Ventas_y_Referencia.xlsx   Excel del proyecto (datos reales + referencia)
│   ├── ventas.csv                             210 registros (generado del Excel)
│   ├── catalogo_geografico.csv                cantón → provincia
│   ├── referencia.csv                         valores esperados del Excel
│   └── benchmark/                             datasets grandes (los crea benchmark.py)
├── prolog/
│   ├── hechos_ventas.pl                       hechos (generados del Excel)
│   ├── ventas_prolog.pl                       las 15 reglas + aprendizaje + benchmark
│   └── conocimiento_aprendido.pl              lo aprendido en ejecución
├── python/
│   ├── extraer_sri.py                         CSV del SRI → Excel del proyecto
│   ├── preparar_datos.py                      Excel → CSV y hechos Prolog
│   ├── ventas_python.py                       las 15 reglas en Python
│   ├── conexion_prolog.py                     ejecuta consultas en SWI-Prolog
│   ├── comparacion.py                         Prolog vs Python vs Excel + casos de prueba
│   ├── benchmark.py                           medición de tiempos y gráfica
│   └── interfaz.py                            interfaz gráfica (Tkinter)
├── resultados/                                CSV de comparación, casos, benchmark y gráfica
└── informe/                                   informe en Word y figuras
```

## 1. Instalar

| Programa | Versión usada | Cómo instalar |
|---|---|---|
| SWI-Prolog | 9.0.4 (sirve 8.4 o superior) | https://www.swi-prolog.org/download/stable · en Windows marque *Add swipl to the system PATH* |
| Python | 3.13 (sirve 3.8 o superior) | https://www.python.org · en Windows marque *Add python.exe to PATH* |
| Tkinter | incluido con Python | En Linux: `sudo apt install python3-tk` |
| matplotlib | 3.x | `pip install matplotlib` (solo para la gráfica del benchmark) |
| openpyxl | 3.x | `pip install openpyxl` (solo si vuelve a generar los datos) |

Comprobar la instalación:

```bash
swipl --version
python --version
```

Si `swipl` no está en el PATH, defina la variable `SWIPL` con la ruta completa, por ejemplo
`set SWIPL=C:\Program Files\swipl\bin\swipl.exe` (Windows).

## 2. Abrir el proyecto

Descomprima el ZIP y abra una terminal en la carpeta `PD4_Proyecto`.
Los datos ya vienen generados. Para regenerarlos desde el archivo del SRI:

```bash
cd python
python extraer_sri.py      # CSV del SRI -> Excel (Datos_Ventas, Referencia_Verificacion...)
python preparar_datos.py   # Excel -> ventas.csv, referencia.csv y prolog/hechos_ventas.pl
```

## 3. Ejecutar SWI-Prolog (consola)

```bash
swipl prolog/ventas_prolog.pl
```

```prolog
?- ventas_canton('Cuenca', T).            % T = 3757847867.34 (USD, ene-jun 2026)
?- provincia_de(C, 'Azuay').              % pulse ; para ver más respuestas (backtracking)
?- dentro_de(canton('Loja'), S).          % recursividad: provincia('Loja') ; pais('Ecuador')
?- sector_mayor_venta(S, T).              % S = 'Comercio'
?- imprimir_resultados.                   % las 15 reglas de una vez
?- aprender_canton('Azogues', 'Cañar').   % aprendizaje (se guarda en archivo)
?- halt.
```

Al cerrar y volver a abrir SWI-Prolog, lo aprendido sigue disponible.

## 4. Ejecutar Python

```bash
cd python
python ventas_python.py          # imprime las 15 reglas con el mismo formato que Prolog
```

## 5. Abrir la interfaz gráfica

```bash
cd python
python interfaz.py
```

Pestañas: **Inicio** (indicadores), **Datos de ventas** (los 210 registros), **Consultas** (Prolog),
**Prolog vs Python**, **Aprendizaje**, **Rendimiento** y **Acerca de**.

**Realizar una consulta:** pestaña *Consultas* → elija la regla (por ejemplo
«R3 · Ventas por cantón») y el valor («Cuenca» o «(todos)») → *Consultar en Prolog*.
Se muestra la consulta Prolog equivalente y su resultado.

**Comparar resultados:** pestaña *Prolog vs Python* → *Comparar consulta*,
*Comparar las 15 reglas* o *Verificar con la hoja de referencia del Excel*.
Verde = coinciden, rojo = no coinciden.

## 6. Comparar desde la terminal

```bash
cd python
python comparacion.py
```

Resultado esperado con los datos originales:

```
1) Prolog vs Python: 73/73 resultados coinciden
2) Hoja de referencia del Excel: 26/26 indicadores coinciden
3) Casos de prueba: 11/11 correctos
```

Archivos: `resultados/comparacion.csv`, `resultados/verificacion_referencia.csv`,
`resultados/casos_prueba.csv`.

## 7. Ejecutar el benchmark

```bash
cd python
python benchmark.py            # 210, 2 100, 21 000 y 210 000 registros (unos minutos)
python benchmark.py --rapido   # 210, 2 100 y 21 000 registros
```

Mide el tiempo **real** de ejecutar 5 veces las 15 reglas (mediana de 3 mediciones) en
Prolog sin tabling, Prolog con tabling y Python. Genera `resultados/benchmark.csv` y
`resultados/grafica_rendimiento.png` (el modo rápido usa archivos `*_rapido`).
Los tiempos dependen del equipo: los del informe se midieron en el equipo descrito en
`resultados/benchmark_equipo.txt`.

## 8. Volver al estado inicial

En la interfaz: *Aprendizaje → Olvidar todo*. En Prolog: `?- olvidar_todo.`
(Python: borre `datos/aprendido_python.json`).

## Notas sobre los datos

- Datos reales del SRI (ventas declaradas, en USD). Un registro no es una transacción:
  es la suma mensual de un sector en un cantón. Por eso el hecho es
  `venta(Id, fecha(Anio,Mes), Canton, Provincia, Sector, VentasLocales, Exportaciones, Total)`.
- **Loja** es cantón y provincia a la vez. Por eso la jerarquía usa términos con nivel,
  `canton('Loja')` y `provincia('Loja')`; de lo contrario, `ubicado_en('Loja','Loja')`
  produciría un ciclo en la recursión.
- Las cifras van de unos USD 79 000 (Construcción en Catamayo, junio) a más de
  USD 4 600 millones (Comercio en Quito, junio): Quito concentra el 87 % del total.
- Los sectores se escriben sin tilde en el programa (`Construccion`); la hoja
  `Sectores_CIIU` del Excel tiene el nombre oficial completo.

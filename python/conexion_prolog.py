"""
conexion_prolog.py
------------------
Ejecuta consultas en SWI-Prolog desde Python.

Se usa el programa 'swipl' en un proceso aparte (módulo subprocess), así
no hace falta instalar ninguna librería puente. Prolog escribe una línea
por respuesta con el formato  Clave|Valor  y Python solo la lee.
"""
import os
import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_PL = RAIZ / "prolog" / "ventas_prolog.pl"


def buscar_swipl():
    """Busca el ejecutable de SWI-Prolog (PATH o rutas típicas)."""
    if os.environ.get("SWIPL"):
        return os.environ["SWIPL"]
    encontrado = shutil.which("swipl")
    if encontrado:
        return encontrado
    for ruta in [r"C:\Program Files\swipl\bin\swipl.exe",
                 r"C:\Program Files (x86)\swipl\bin\swipl.exe",
                 "/Applications/SWI-Prolog.app/Contents/MacOS/swipl",
                 "/opt/homebrew/bin/swipl", "/usr/local/bin/swipl"]:
        if Path(ruta).exists():
            return ruta
    raise FileNotFoundError(
        "No se encontró SWI-Prolog. Instálelo desde https://www.swi-prolog.org "
        "y agréguelo al PATH (o defina la variable SWIPL con la ruta).")


def atomo(texto):
    """Convierte un texto en átomo Prolog: 'Cañar' -> 'Ca\\xf1\\ar'.
    Los caracteres no ASCII se escriben como escapes para que funcionen
    en cualquier sistema operativo."""
    partes = []
    for ch in str(texto):
        if ch in "'\\":
            partes.append("\\" + ch)
        elif ord(ch) < 128:
            partes.append(ch)
        else:
            partes.append(f"\\x{ord(ch):x}\\")
    return "'" + "".join(partes) + "'"


def ejecutar(objetivo, archivo=ARCHIVO_PL, banderas=None, tiempo_max=600):
    """Carga ventas_prolog.pl, ejecuta 'objetivo' y devuelve las líneas."""
    previos = ""
    for nombre, valor in (banderas or {}).items():
        previos += f"create_prolog_flag({nombre}, {valor}, []), "
    if banderas:
        # las banderas deben existir ANTES de cargar el archivo
        meta = f"{previos}consult({atomo(Path(archivo).as_posix())}), {objetivo}"
        comando = [buscar_swipl(), "-q", "-g", meta, "-t", "halt"]
    else:
        comando = [buscar_swipl(), "-q", "-g", objetivo, "-t", "halt", str(archivo)]
    entorno = dict(os.environ, LANG="C.UTF-8", LC_ALL="C.UTF-8")
    proceso = subprocess.run(comando, capture_output=True, timeout=tiempo_max,
                             env=entorno, cwd=str(RAIZ))
    salida = proceso.stdout.decode("utf-8", errors="replace")
    errores = proceso.stderr.decode("utf-8", errors="replace")
    if proceso.returncode != 0:
        raise RuntimeError(f"Error al ejecutar Prolog:\n{errores or salida}")
    return [linea for linea in salida.splitlines() if linea.strip()]


def termino(param):
    """Parámetro de la interfaz -> término Prolog."""
    if param is None or param == "":
        return "_"
    if isinstance(param, (int, float)):
        return str(param)
    return atomo(param)


def responder(regla, param=None):
    """Consulta una regla en Prolog. Devuelve lista de (clave, valor)."""
    lineas = ejecutar(f"responder({regla}, {termino(param)})")
    if lineas == ["SIN_RESULTADOS"]:
        return []
    return [tuple(linea.split("|", 1)) for linea in lineas]


def todos_los_resultados():
    """Las 15 reglas en Prolog: lista de (regla, clave, valor)."""
    return [tuple(linea.split("|", 2)) for linea in ejecutar("imprimir_resultados")]


def texto_consulta(regla, param=None):
    """Texto de la consulta Prolog equivalente (para mostrar en pantalla)."""
    return f"?- responder({regla}, {termino(param)})."

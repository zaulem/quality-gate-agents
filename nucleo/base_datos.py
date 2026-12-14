"""Base de datos SQLite (data-model.md).

Solo guarda y lee. Los cálculos de la comparación están en nucleo/metricas.py.
Cada función abre y cierra su propia conexión: Streamlit usa varios hilos y una
conexión de SQLite no puede compartirse entre ellos.
"""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

RUTA_BD = Path(__file__).resolve().parents[1] / "quality_gate.db"

ESQUEMA = """
CREATE TABLE IF NOT EXISTS ejecuciones (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    especificacion_id   TEXT    NOT NULL,
    especificacion      TEXT,
    modo                TEXT    NOT NULL CHECK (modo IN ('con_controles', 'sin_controles')),
    modelo              TEXT    NOT NULL,
    estado              TEXT    NOT NULL CHECK (estado IN ('completada', 'error')),
    motivo_error        TEXT,
    fecha               TEXT    NOT NULL,
    duracion_segundos   REAL    NOT NULL,
    llamadas_modelo     INTEGER NOT NULL,
    plan                TEXT,
    codigo              TEXT,
    pruebas             TEXT,
    pruebas_total       INTEGER,
    pruebas_fallidas    INTEGER,
    salida_pruebas      TEXT,
    cobertura           REAL,
    mutantes_total      INTEGER,
    mutantes_detectados INTEGER,
    mutacion            REAL,
    mutantes_sobrevivientes TEXT,
    respuesta_revisor   TEXT,
    veredicto           TEXT    CHECK (veredicto IN ('aceptado', 'rechazado', 'revision_humana')),
    reglas_evaluadas    TEXT,
    ocultas_total       INTEGER,
    ocultas_fallidas    INTEGER
);

CREATE TABLE IF NOT EXISTS decisiones_humanas (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ejecucion_id  INTEGER NOT NULL UNIQUE REFERENCES ejecuciones (id),
    decision      TEXT    NOT NULL CHECK (decision IN ('aprobado', 'rechazado')),
    quien         TEXT    NOT NULL,
    fecha         TEXT    NOT NULL,
    comentario    TEXT
);
"""

COLUMNAS_EJECUCION = (
    "especificacion_id", "especificacion", "modo", "modelo", "estado", "motivo_error", "fecha",
    "duracion_segundos", "llamadas_modelo", "plan", "codigo", "pruebas",
    "pruebas_total", "pruebas_fallidas", "salida_pruebas", "cobertura", "mutantes_total",
    "mutantes_detectados", "mutacion", "mutantes_sobrevivientes", "respuesta_revisor", "veredicto",
    "reglas_evaluadas", "ocultas_total", "ocultas_fallidas",
)
COLUMNAS_JSON = ("especificacion", "mutantes_sobrevivientes", "respuesta_revisor", "reglas_evaluadas")
# Columnas agregadas después de la primera versión: una base anterior las recibe vacías.
COLUMNAS_AGREGADAS = {"salida_pruebas": "TEXT", "mutantes_sobrevivientes": "TEXT", "especificacion": "TEXT"}


def conectar(ruta=None):
    """Abre una conexión nueva, con llaves foráneas activas y las tablas creadas."""
    conexion = sqlite3.connect(ruta or RUTA_BD)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    conexion.executescript(ESQUEMA)
    _agregar_columnas_faltantes(conexion)
    return conexion


def _agregar_columnas_faltantes(conexion):
    """Pone al día una base anterior sin tocar sus datos (data-model.md)."""
    existentes = {fila["name"] for fila in conexion.execute("PRAGMA table_info(ejecuciones)")}
    for columna, tipo in COLUMNAS_AGREGADAS.items():
        if columna not in existentes:
            try:
                # Nombres fijos de este módulo, nunca datos externos.
                conexion.execute(f"ALTER TABLE ejecuciones ADD COLUMN {columna} {tipo}")
            except sqlite3.OperationalError as error:
                # Otra conexión pudo agregarla entre la lectura y este cambio.
                if "duplicate column name" not in str(error):
                    raise
    conexion.commit()


def _a_diccionario(fila):
    datos = dict(fila)
    for columna in COLUMNAS_JSON:
        if datos.get(columna) is not None:
            datos[columna] = json.loads(datos[columna])
    return datos


def guardar_ejecucion(datos, ruta=None):
    """Guarda una ejecución y devuelve su id. Los campos que falten quedan nulos."""
    valores = []
    for columna in COLUMNAS_EJECUCION:
        valor = datos.get(columna)
        if columna in COLUMNAS_JSON and valor is not None:
            valor = json.dumps(valor, ensure_ascii=False)
        valores.append(valor)
    marcadores = ", ".join("?" for _ in COLUMNAS_EJECUCION)
    consulta = f"INSERT INTO ejecuciones ({', '.join(COLUMNAS_EJECUCION)}) VALUES ({marcadores})"
    with closing(conectar(ruta)) as conexion, conexion:
        return conexion.execute(consulta, valores).lastrowid


def obtener_ejecucion(ejecucion_id, ruta=None):
    """Devuelve la ejecución con su decisión humana (o None), o None si no existe."""
    with closing(conectar(ruta)) as conexion:
        fila = conexion.execute("SELECT * FROM ejecuciones WHERE id = ?", (ejecucion_id,)).fetchone()
        if fila is None:
            return None
        datos = _a_diccionario(fila)
        decision = conexion.execute(
            "SELECT decision, quien, fecha, comentario FROM decisiones_humanas WHERE ejecucion_id = ?",
            (ejecucion_id,),
        ).fetchone()
    datos["decision_humana"] = dict(decision) if decision else None
    return datos


def listar_ejecuciones(ruta=None):
    """Devuelve todas las ejecuciones, de la más reciente a la más antigua."""
    with closing(conectar(ruta)) as conexion:
        filas = conexion.execute("SELECT * FROM ejecuciones ORDER BY id DESC").fetchall()
    return [_a_diccionario(fila) for fila in filas]


def registrar_decision(ejecucion_id, decision, quien, fecha, comentario=None, ruta=None):
    """Guarda la decisión humana (RN-07). Solo para ejecuciones en revisión humana, una vez."""
    with closing(conectar(ruta)) as conexion, conexion:
        fila = conexion.execute("SELECT veredicto FROM ejecuciones WHERE id = ?", (ejecucion_id,)).fetchone()
        if fila is None:
            raise ValueError(f"No existe la ejecución {ejecucion_id}")
        if fila["veredicto"] != "revision_humana":
            raise ValueError(f"La ejecución {ejecucion_id} no está en revisión humana")
        try:
            conexion.execute(
                "INSERT INTO decisiones_humanas (ejecucion_id, decision, quien, fecha, comentario)"
                " VALUES (?, ?, ?, ?, ?)",
                (ejecucion_id, decision, quien, fecha, comentario),
            )
        except sqlite3.IntegrityError as error:
            if "UNIQUE" in str(error):
                raise ValueError(f"La ejecución {ejecucion_id} ya tiene una decisión") from error
            raise

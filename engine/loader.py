"""
Carga y limpieza del catálogo de Correos de México (SEPOMEX).

Formatos que acepta (pensado para la RONDA SORPRESA):
- El TXT oficial (CPdescarga.txt): separado por '|', codificación latin-1,
  con una línea de aviso legal antes del encabezado.
- CSV separado por ',' ';' o tabulador, en UTF-8 o latin-1.
- Columnas en cualquier orden: se buscan por NOMBRE (d_codigo, d_asenta, ...),
  sin importar mayúsculas.

Limpieza que hace (y cuenta en el reporte):
- Quita espacios extra.
- CP con ceros perdidos (Excel convierte "01000" en "1000") -> lo rellena a 5 dígitos.
- CP inválido (letras, vacío, más de 5 dígitos) -> descarta la fila.
- Colonia vacía -> descarta la fila.
- Duplicados (mismo CP + colonia + municipio) -> los cuenta; si dedup=True los quita.
"""

import csv
import io

from .linear import DynamicArray
from .hash_table import HashTable
from .text import clean_spaces, normalize


class Record:
    """Un asentamiento (colonia, fraccionamiento, ranchería, ...)."""
    __slots__ = ("cp", "cp_int", "colonia", "tipo", "municipio", "estado",
                 "ciudad", "zona", "oficina")

    def __init__(self, cp, colonia, tipo, municipio, estado, ciudad="", zona="", oficina=""):
        self.cp = cp
        self.cp_int = int(cp)
        self.colonia = colonia
        self.tipo = tipo
        self.municipio = municipio
        self.estado = estado
        self.ciudad = ciudad
        self.zona = zona
        self.oficina = oficina

    def __repr__(self):
        return f"Record({self.cp}, {self.colonia!r}, {self.municipio}, {self.estado})"

    def pretty(self):
        return f"{self.cp} | {self.colonia} ({self.tipo}) | {self.municipio}, {self.estado}"


# nombre "lógico" -> posibles nombres de columna en el archivo
COLUMNS = (
    ("cp", ("d_codigo", "codigo_postal", "cp", "codigo")),
    ("colonia", ("d_asenta", "asentamiento", "colonia")),
    ("tipo", ("d_tipo_asenta", "tipo_asentamiento", "tipo")),
    ("municipio", ("d_mnpio", "municipio")),
    ("estado", ("d_estado", "estado")),
    ("ciudad", ("d_ciudad", "ciudad")),
    ("zona", ("d_zona", "zona")),
    ("oficina", ("c_oficina", "oficina")),
)


class LoadReport:
    def __init__(self):
        self.read = 0
        self.loaded = 0
        self.bad_cp = 0
        self.fixed_cp = 0
        self.empty_name = 0
        self.duplicates = 0
        self.dropped_duplicates = 0
        self.encoding = ""
        self.delimiter = ""

    def __str__(self):
        return (f"filas leídas={self.read}  cargadas={self.loaded}  "
                f"CP inválidos={self.bad_cp}  CP reparados={self.fixed_cp}  "
                f"sin nombre={self.empty_name}  duplicados={self.duplicates} "
                f"(quitados={self.dropped_duplicates})  "
                f"[{self.encoding}, separador {self.delimiter!r}]")


def _read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace"), "latin-1"


def _clean_cp(value, report):
    v = (value or "").strip()
    if v.endswith(".0"):           # "97000.0" (viene de Excel)
        v = v[:-2]
    if not v.isdigit() or len(v) > 5:
        report.bad_cp += 1
        return None
    if len(v) < 5:
        report.fixed_cp += 1
        v = v.zfill(5)
    if v == "00000":
        report.bad_cp += 1
        return None
    return v


def load_records(path, limit=None, dedup=False):
    """Lee el archivo y regresa (DynamicArray de Record, LoadReport)."""
    report = LoadReport()
    text, report.encoding = _read_text(path)
    lines = text.splitlines()

    # buscar la línea de encabezado (la que contiene d_codigo o cp)
    header_i = -1
    for i in range(min(len(lines), 20)):
        low = lines[i].lower()
        if "d_codigo" in low or "codigo_postal" in low:
            header_i = i
            break
    if header_i == -1:
        raise ValueError("No encontré el encabezado (columna d_codigo) en las primeras 20 líneas")

    header_line = lines[header_i]
    delim = "|"
    for d in ("|", "\t", ";", ","):
        if d in header_line:
            delim = d
            break
    report.delimiter = delim

    reader = csv.reader(io.StringIO("\n".join(lines[header_i:])), delimiter=delim)
    header = [h.strip().lower() for h in next(reader)]
    pos = HashTable()
    for logical, options in COLUMNS:
        for opt in options:
            if opt in header:
                pos.put(logical, header.index(opt))
                break
    for required in ("cp", "colonia", "municipio", "estado"):
        if not pos.contains(required):
            raise ValueError(f"Falta la columna obligatoria: {required}")

    def col(row, name):
        i = pos.get(name)
        if i is None or i >= len(row):
            return ""
        return clean_spaces(row[i])

    records = DynamicArray(1024)
    seen = HashTable(capacity=1 << 16)
    for row in reader:
        if not row or not "".join(row).strip():
            continue                          # línea vacía
        report.read += 1
        cp = _clean_cp(row[pos.get("cp")] if pos.get("cp") < len(row) else "", report)
        if cp is None:
            continue
        colonia = col(row, "colonia")
        if not colonia:
            report.empty_name += 1
            continue
        rec = Record(cp, colonia, col(row, "tipo"), col(row, "municipio"),
                     col(row, "estado"), col(row, "ciudad"), col(row, "zona"),
                     col(row, "oficina"))
        dkey = f"{cp}|{normalize(colonia)}|{normalize(rec.municipio)}"
        if seen.contains(dkey):
            report.duplicates += 1
            if dedup:
                report.dropped_duplicates += 1
                continue
        else:
            seen.put(dkey, True)
        records.append(rec)
        report.loaded += 1
        if limit is not None and report.loaded >= limit:
            break
    return records, report

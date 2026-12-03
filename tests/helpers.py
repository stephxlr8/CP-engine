"""Datos de prueba pequeños, hechos a mano, en el formato oficial de SEPOMEX."""

import os
import tempfile

HEADER = ("d_codigo|d_asenta|d_tipo_asenta|D_mnpio|d_estado|d_ciudad|d_CP|c_estado|"
          "c_oficina|c_CP|c_tipo_asenta|c_mnpio|id_asenta_cpcons|d_zona|c_cve_ciudad")

ROWS = [
    "97000|Mérida Centro|Colonia|Mérida|Yucatán|Mérida|97002|31|97002||09|050|0001|Urbano|01",
    "97000|La Quinta|Fraccionamiento|Mérida|Yucatán|Mérida|97002|31|97002||21|050|0894|Urbano|01",
    "97070|García Ginerés|Colonia|Mérida|Yucatán|Mérida|97002|31|97002||09|050|0010|Urbano|01",
    "97115|San Ramón Norte|Colonia|Mérida|Yucatán|Mérida|97002|31|97002||09|050|0100|Urbano|01",
    "97119|Santa Gertrudis Copó|Colonia|Mérida|Yucatán|Mérida|97002|31|97002||09|050|0120|Urbano|01",
    "97300|Conkal|Pueblo|Conkal|Yucatán||97002|31|97002||28|013|0001|Rural|",
    "97370|Kanasín Centro|Colonia|Kanasín|Yucatán|Kanasín|97371|31|97371||09|041|0001|Urbano|02",
    "97320|Progreso de Castro Centro|Colonia|Progreso|Yucatán|Progreso|97321|31|97321||09|059|0001|Urbano|03",
    "97390|Ixil|Pueblo|Ixil|Yucatán||97321|31|97321||28|038|0001|Rural|",
    "97780|Valladolid Centro|Colonia|Valladolid|Yucatán|Valladolid|97781|31|97781||09|102|0001|Urbano|04",
    "24000|San Francisco de Campeche Centro|Colonia|Campeche|Campeche|San Francisco de Campeche|24001|04|24001||09|002|0001|Urbano|01",
    "24010|Santa Ana|Barrio|Campeche|Campeche|San Francisco de Campeche|24001|04|24001||02|002|0002|Urbano|01",
    "01000|San Ángel|Colonia|Álvaro Obregón|Ciudad de México|Ciudad de México|01001|09|01001||09|010|0001|Urbano|01",
    "01010|Los Alpes|Colonia|Álvaro Obregón|Ciudad de México|Ciudad de México|01001|09|01001||09|010|0005|Urbano|01",
]

LEGAL = "El Catálogo Nacional de Códigos Postales, es elaborado por Correos de México."


def write_sample(rows=None, encoding="latin-1", legal=True, header=HEADER, sep="|"):
    rows = ROWS if rows is None else rows
    fd, path = tempfile.mkstemp(suffix=".txt")
    os.close(fd)
    lines = ([LEGAL] if legal else []) + [header.replace("|", sep)] + [r.replace("|", sep) for r in rows]
    with open(path, "w", encoding=encoding, newline="") as f:
        f.write("\r\n".join(lines) + "\r\n")
    return path


def sample_records():
    from engine import load_records
    path = write_sample()
    try:
        recs, _ = load_records(path)
    finally:
        os.remove(path)
    return recs

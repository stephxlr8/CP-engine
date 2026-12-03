"""Normalización de texto: minúsculas, sin acentos, espacios limpios.

"Mérida Centro" -> "merida centro"   |   "PEÑITA  " -> "penita"

Así el usuario puede escribir sin acentos y encuentra lo mismo, y al ordenar
"Álvaro Obregón" no se va hasta el final (en Unicode, 'Á' > 'Z').
"""

import unicodedata


def normalize(text):
    if text is None:
        return ""
    decomposed = unicodedata.normalize("NFD", text.strip().lower())
    out = ""
    prev_space = False
    for ch in decomposed:
        if unicodedata.combining(ch):      # acento suelto: se descarta
            continue
        if ch.isspace():
            if not prev_space:
                out += " "
            prev_space = True
        else:
            out += ch
            prev_space = False
    return out.strip()


def clean_spaces(text):
    """Quita espacios extra pero respeta mayúsculas y acentos."""
    return " ".join(text.split()) if text else ""

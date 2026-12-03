import unicodedata


def normalize(text):
    if text is None:
        return ""
    decomposed = unicodedata.normalize("NFD", text.strip().lower())
    out = ""
    prev_space = False
    for ch in decomposed:
        if unicodedata.combining(ch):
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
    return " ".join(text.split()) if text else ""

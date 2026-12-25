import unicodedata
def normalized(s):
    if not isinstance(s,str): raise ValueError("expected text")
    return " ".join(unicodedata.normalize("NFC",s).split()).casefold()

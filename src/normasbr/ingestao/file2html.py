from pathlib import Path

from normasbr.ingestao.normativa_bruta import NormativaBruta

BOM_UTF8 = b"\xef\xbb\xbf"
BOM_UTF16 = (b"\xff\xfe", b"\xfe\xff")


def decodificar(dados: bytes) -> str:
    """Decodifica bytes de HTML: o BOM manda; sem ele, tenta utf-8 e depois cp1252.

    Algumas páginas do Planalto são servidas em UTF-16LE; decodificadas como cp1252
    elas passam sem erro e viram mojibake silencioso.
    """
    if dados.startswith(BOM_UTF16):
        if len(dados) % 2:
            # arquivo truncado no meio do último code unit
            dados = dados[:-1]
        return dados.decode("utf-16", errors="replace")
    if dados.startswith(BOM_UTF8):
        return dados.decode("utf-8-sig", errors="replace")

    for enc in ("utf-8", "cp1252", "latin1"):
        try:
            return dados.decode(enc)
        except UnicodeDecodeError:
            continue

    return dados.decode("utf-8", errors="replace")


def extrair_html(path: str) -> NormativaBruta:
    return NormativaBruta(texto=decodificar(Path(path).read_bytes()), origem=path)

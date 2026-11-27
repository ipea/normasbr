from pathlib import Path

from normasbr.ingestao.file2html import decodificar
from normasbr.ingestao.normativa_bruta import NormativaBruta


def extrair_html(path: str) -> NormativaBruta:
    texto = decodificar(Path(path).read_bytes())
    return NormativaBruta(texto=_converter(texto), origem=path)


def _converter(texto: str):
    body = [f"<p>{linha}</p>" for linha in texto.splitlines() if len(linha)]
    return f"<html><body>{'\n'.join(body)}</body></html>"

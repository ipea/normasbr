import pytest

from normasbr.ingestao.file2html import decodificar
from normasbr.ingestao.txt2html import extrair_html

CONTEUDO = "LEI Nº 11.340\nArt. 1º - Fica criada a Maria da Penha."


@pytest.mark.parametrize(
    "dados",
    [
        CONTEUDO.encode("utf-16"),
        b"\xef\xbb\xbf" + CONTEUDO.encode("utf-8"),
        CONTEUDO.encode("utf-8"),
        CONTEUDO.encode("cp1252"),
    ],
)
def test_decodificar_respeita_bom_e_cp1252(dados):
    assert decodificar(dados) == CONTEUDO


def test_decodificar_utf16_truncado_no_ultimo_byte():
    assert decodificar(CONTEUDO.encode("utf-16")[:-1]).startswith("LEI Nº 11.340")


def test_txt_em_utf16_gera_paragrafos(tmp_path):
    arquivo = tmp_path / "lei.txt"
    arquivo.write_bytes(CONTEUDO.encode("utf-16"))

    html = extrair_html(str(arquivo)).texto

    assert "<p>LEI Nº 11.340</p>" in html
    assert "<p>Art. 1º - Fica criada a Maria da Penha.</p>" in html

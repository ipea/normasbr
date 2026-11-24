"""API de alto nível: o pipeline completo em uma chamada."""

from pathlib import Path

from normasbr.estrutura.estruturador import estruturar
from normasbr.estrutura.modelo import Normativa
from normasbr.ingestao.despachante import despachar_ingestao
from normasbr.segmentacao.extrator_blocos import extrair_blocos
from normasbr.segmentacao.segmentador import Segmentador


def processar(
    entrada: str | Path,
    *,
    leniente: bool = True,
    progresso: bool = False,
) -> list[Normativa]:
    """Ingere, segmenta e estrutura uma normativa ou um diretório de normativas.

    Aceita URL, arquivo HTML/PDF/DOCX/TXT ou diretório. É o caminho recomendado
    para uso como biblioteca.

    Examples:
        O conversor de ``.txt`` coloca cada linha em um ``<p>``:

        >>> import tempfile, normasbr
        >>> from pathlib import Path
        >>> texto = \"\"\"LEI Nº 1, DE 2024
        ... Dispõe sobre o exemplo.
        ... Art. 1º Cria o exemplo.
        ... § 1º Com parágrafo.\"\"\"
        >>> with tempfile.TemporaryDirectory() as tmp:
        ...     arquivo = Path(tmp, "lei.txt")
        ...     _ = arquivo.write_text(texto, encoding="utf-8")
        ...     normas = normasbr.processar(arquivo)
        >>> normas[0].filhos[0].filhos[0].texto
        '§ 1º Com parágrafo.'

    Args:
        entrada: URL ou caminho de arquivo/diretório.
        leniente: quando ``True``, segmentos que não puderem ser encaixados são
            ignorados; quando ``False``, levanta
            `EstruturacaoInvalida`.
        progresso: exibe a barra de progresso da ingestão.

    Returns:
        Lista de `Normativa` não vazias.
    """
    segmentador = Segmentador()
    normas: list[Normativa] = []

    for bruta in despachar_ingestao(entrada, progresso=progresso):
        segmentos = segmentador.segmentar(extrair_blocos(bruta))
        normas += estruturar(segmentos, leniente=leniente)

    return normas

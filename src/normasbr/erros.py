"""Erros públicos do normasbr; todos herdam de `ErroNormasbr`."""


class ErroNormasbr(Exception):
    """Erro base da biblioteca."""


class EntradaInvalida(ErroNormasbr, ValueError):
    """Entrada inexistente, ilegível ou com formato não suportado."""


class EstruturacaoInvalida(ErroNormasbr):
    """Segmento que não pôde ser encaixado na árvore da normativa."""

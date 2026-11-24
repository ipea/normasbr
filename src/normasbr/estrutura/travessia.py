from collections.abc import Iterator, Sequence

from normasbr.estrutura.modelo import (
    Agrupador,
    AlteracaoAgrupador,
    AlteracaoDispositivo,
    AlteracaoEmenta,
    BlocoAlteracao,
    ContextoAlteracaoAgrupador,
    ContextoAlteracaoDispositivo,
    Dispositivo,
    Elemento,
    ElementoIntermediario,
    Modificavel,
    Normativa,
)


def gerar_texto(elem: Elemento) -> list[str]:
    """Renderiza um único elemento como linhas de texto.

    Examples:
        >>> import normasbr
        >>> bruta = normasbr.NormativaBruta(
        ...     texto="<p>LEI Nº 1, DE 2024<br>Dispõe sobre o exemplo.<br>"
        ...     "Art. 1º Cria o exemplo.</p>",
        ...     origem="lei",
        ... )
        >>> segmentos = normasbr.Segmentador().segmentar(
        ...     normasbr.extrair_blocos(bruta)
        ... )
        >>> normas = normasbr.estruturar(segmentos)
        >>> normasbr.gerar_texto(normas[0])
        ['Normativa: LEI Nº 1, DE 2024', 'Ementa: Dispõe sobre o exemplo.', '']
    """
    match elem:
        case Normativa(nome=nome, ementa=ementas):
            ementas = [e.texto for e in ementas if e.efetivo]
            ementa = [f"Ementa: {ementas[0]}" if len(ementas) else ""]
            return [f"Normativa: {nome}"] + ementa + [""]
        case Agrupador(id=id, texto=texto, tipo=tipo):
            return [f"{tipo} {id}{' - ' + texto if texto else ''}"] + [""]
        case Dispositivo(texto=texto):
            return [texto]
        case BlocoAlteracao():
            return ['"""']
        case ContextoAlteracaoDispositivo(id=id):
            return [f"{id}"] + ["......."]
        case ContextoAlteracaoAgrupador(id=id):
            return [f"{id}"] + ["......."]
        case AlteracaoDispositivo(id=id, texto=texto):
            return [f"{texto}"]
        case AlteracaoEmenta(texto=texto):
            return [texto]
        case AlteracaoAgrupador(id=id, texto=texto):
            return [f"{id}{' - ' + texto if texto else ''}"]
        case _:
            return [str(elem)]


def procurar_dispositivos(
    normas: list[Normativa], tipo_dispositivo: str
) -> Iterator[list[ElementoIntermediario]]:
    """Percorre a árvore e devolve a pilha até cada dispositivo do tipo pedido.

    Cada item produzido é o caminho ``[norma, ..., dispositivo]``, útil para
    montar o contexto textual do dispositivo.

    Examples:
        >>> import normasbr
        >>> bruta = normasbr.NormativaBruta(
        ...     texto="<p>LEI Nº 1, DE 2024<br>Dispõe sobre o exemplo.<br>"
        ...     "Art. 1º Cria o exemplo.<br>§ 1º Com parágrafo.</p>",
        ...     origem="lei",
        ... )
        >>> segmentos = normasbr.Segmentador().segmentar(
        ...     normasbr.extrair_blocos(bruta)
        ... )
        >>> normas = normasbr.estruturar(segmentos)
        >>> pilhas = list(normasbr.procurar_dispositivos(normas, "artigo"))
        >>> pilhas[0][-1].texto
        'Art. 1º Cria o exemplo.'
    """
    pendentes: list[list[ElementoIntermediario]] = [
        [norma, f]
        for norma in normas
        for f in norma.filhos
        if isinstance(f, ElementoIntermediario) and getattr(f, "efetivo", False)
    ][::-1]

    while len(pendentes) > 0:
        pilha_atual = pendentes.pop(-1)

        elemento = pilha_atual[-1]
        if isinstance(elemento, Modificavel) and not elemento.efetivo:
            continue

        elif isinstance(elemento, Dispositivo):
            if elemento.tipo == tipo_dispositivo:
                yield pilha_atual

        elif isinstance(elemento, ElementoIntermediario):
            pendentes += [
                pilha_atual + [f]
                for f in elemento.filhos
                if isinstance(f, ElementoIntermediario)
            ][::-1]


def gerar_visualizacao_textual(pilha: Sequence[ElementoIntermediario]) -> str:
    """Renderiza a pilha de uma normativa/dispositivo como texto legível.

    Examples:
        >>> import normasbr
        >>> bruta = normasbr.NormativaBruta(
        ...     texto="<p>LEI Nº 1, DE 2024<br>Dispõe sobre o exemplo.<br>"
        ...     "Art. 1º Cria o exemplo.<br>§ 1º Com parágrafo.</p>",
        ...     origem="lei",
        ... )
        >>> segmentos = normasbr.Segmentador().segmentar(
        ...     normasbr.extrair_blocos(bruta)
        ... )
        >>> normas = normasbr.estruturar(segmentos)
        >>> pilha = next(normasbr.procurar_dispositivos(normas, "artigo"))
        >>> texto = normasbr.gerar_visualizacao_textual(pilha)
        >>> texto.splitlines()[0]
        'Normativa: LEI Nº 1, DE 2024'
        >>> texto.splitlines()[3]
        'Art. 1º Cria o exemplo.'
    """
    res = [linha for elem in pilha for linha in gerar_texto(elem)]

    pendentes = pilha[-1].filhos[::-1]
    while len(pendentes):
        f = pendentes.pop(-1)
        res += gerar_texto(f)
        if isinstance(f, ElementoIntermediario):
            pendentes += f.filhos[::-1]

    return "\n".join(res)

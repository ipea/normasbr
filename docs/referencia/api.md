# Referência da API

Assinaturas e docstrings da API pública. Para o uso, veja
[Biblioteca](../guia/biblioteca.md) e [Pipeline](../conceitos/pipeline.md).

## Funções

::: normasbr
    options:
      show_root_heading: false
      heading_level: 3
      members:
        - processar
        - despachar_ingestao
        - extrair_blocos
        - estruturar
        - formatar_normativas_yml
        - formatar_normativas_json
        - carregar_normativas
        - procurar_dispositivos
        - gerar_visualizacao_textual
        - gerar_texto

## Modelo de dados

::: normasbr.estrutura.modelo
    options:
      show_root_heading: false
      heading_level: 3
      members:
        - Normativa
        - Agrupador
        - Dispositivo
        - Ementa
        - Pena
        - Link
        - BlocoAlteracao
        - AlteracaoEmenta
        - AlteracaoAgrupador
        - AlteracaoDispositivo
        - ContextoAlteracaoAgrupador
        - ContextoAlteracaoDispositivo

## Ingestão e segmentação

::: normasbr.ingestao.normativa_bruta
    options:
      show_root_heading: false
      heading_level: 3
      members:
        - NormativaBruta

::: normasbr.segmentacao.extrator_blocos
    options:
      show_root_heading: false
      heading_level: 3
      members:
        - Bloco

::: normasbr.segmentacao.segmentador
    options:
      show_root_heading: false
      heading_level: 3
      members:
        - Segmentador
        - Segmento

## Erros

::: normasbr.erros
    options:
      show_root_heading: false
      heading_level: 3

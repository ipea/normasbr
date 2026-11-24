# Uso como biblioteca

Requer Python 3.12+. Instalação: `uv add normasbr` ou `pip install normasbr`.

## Função Principal

`processar` aceita caminho de arquivo, diretório ou URL e devolve
`list[Normativa]` — veja o [exemplo de saída](../index.md#uso-rapido).

- `leniente` (`True` por padrão): documentos que não puderem ser estruturados
  são ignorados em vez de interromper o lote;
- `progresso` (`False` por padrão): barra de progresso da ingestão, desligada
  para não poluir bibliotecas e notebooks.

```python
# falha no primeiro documento problemático, em vez de ignorá-lo
normas = normasbr.processar("documentos/", leniente=False, progresso=True)
```

## Passo a passo

Cada etapa do [pipeline](../conceitos/pipeline.md) também é pública. Útil para
depurar a classificação:

```python
import normasbr

brutas = normasbr.despachar_ingestao("l13709.htm")      # list[NormativaBruta]
blocos = normasbr.extrair_blocos(brutas[0])             # list[Bloco]
segmentos = normasbr.Segmentador().segmentar(blocos)    # list[Segmento]
normas = normasbr.estruturar(segmentos, leniente=True)  # list[Normativa]

for segmento in segmentos:
    print(f"{segmento.tipo:20} {segmento.texto[:70]}")
```

## Percorrer o resultado

`procurar_dispositivos` devolve a pilha `[norma, ..., dispositivo]` até cada
dispositivo do tipo pedido. `gerar_visualizacao_textual` transforma a pilha em
um bloco de texto com norma, ementa, agrupadores e dispositivos descendentes —
o formato útil para busca e RAG:

```python
# contexto completo de cada artigo
for pilha in normasbr.procurar_dispositivos(normas, "artigo"):
    print(normasbr.gerar_visualizacao_textual(pilha))
```

A visualização inclui dispositivos revogados. Além disso, a busca só desce por
agrupadores: parágrafos, incisos e alíneas dentro de artigos não são retornados.
Para percorrer qualquer nível, use uma travessia própria:

```python
from normasbr import Dispositivo

def percorrer(elemento):
    yield elemento
    for filho in getattr(elemento, "filhos", []):
        yield from percorrer(filho)

# efetivo=False é indício de revogação ou veto, não garantia jurídica
for norma in normas:
    for elemento in percorrer(norma):
        if isinstance(elemento, Dispositivo) and elemento.efetivo:
            print(elemento.tipo, elemento.id, elemento.texto[:60])
```

## Serializar e reler

A saída sempre tem a chave `normas` e uma ordem fixa de campos (`classe`,
`tipo`, `id`, `nome`, `origem`, `efetivo`, `ementa`, `texto`, `nome_penal`,
`notas_status`, `preambulo`, `links`, `filhos`), para deixar o diff entre
versões legível. Campos vazios aparecem como `[]`, `null` ou `""`.

```python
from pathlib import Path

import normasbr

# YAML e JSON; o JSON é indentado e não escapa Unicode
Path("normas.yml").write_text(
    normasbr.formatar_normativas_yml(normas), encoding="utf-8"
)
Path("normas.json").write_text(
    normasbr.formatar_normativas_json(normas), encoding="utf-8"
)
```

`carregar_normativas` detecta YAML ou JSON pela extensão e aceita tanto
`{"normas": [...]}` quanto uma lista na raiz:

```python
normas = normasbr.carregar_normativas("normas.yml")
```

Arquivo inexistente, extensão desconhecida ou conteúdo inválido levantam
`EntradaInvalida`. O esquema é o dos modelos Pydantic (veja
[Modelo de dados](../referencia/api.md#modelo-de-dados)); para validar a saída em
outro sistema, gere o JSON Schema:

```python
import json

from normasbr.estrutura.modelo import Normativa

print(json.dumps(Normativa.model_json_schema(), indent=2, ensure_ascii=False))
```

## Erros

```python
from normasbr import EntradaInvalida, ErroNormasbr, processar

try:
    normas = processar("documento.pdf")
except EntradaInvalida as erro:
    print("entrada ruim:", erro)
except ErroNormasbr as erro:
    print("falha da biblioteca:", erro)
```

- `EntradaInvalida`: caminho inexistente, extensão não suportada ou conteúdo
  inválido ao carregar YAML/JSON. Herda de `ValueError`.
- `EstruturacaoInvalida`: algum segmento não encontrou pai e `leniente=False`.
- `ErroNormasbr`: base de todos os erros da biblioteca.

Em diretórios, arquivos com extensão desconhecida são ignorados e um
`UserWarning` é emitido com a lista.

## Segmentador customizado

`Segmentador` aceita listas próprias de regras e heurísticas:

```python
from normasbr import Segmentador

segmentador = Segmentador(regras=[], heuristicas=[])
segmentos = segmentador.segmentar(blocos)
```

As listas recebidas são copiadas. Sem argumentos, a instância recebe uma cópia de
`REGRAS_PADRAO` e `HEURISTICAS_PADRAO`, então alterar essas listas globais não
afeta segmentadores já criados.

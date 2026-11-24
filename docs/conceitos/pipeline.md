# Pipeline

Quatro etapas, em parte inspiradas em compiladores:

```text
entrada ──▶ ingestão ──▶ HTML canônico
        ──▶ extração ──▶ blocos de texto
        ──▶ segmentação ──▶ segmentos classificados
        ──▶ estruturação ──▶ árvore de Normativa
```

`normasbr.processar()` executa todas. Cada etapa também pode ser chamada
isoladamente; veja [Uso como biblioteca](../guia/biblioteca.md).

## Ingestão

Único ponto que conhece formatos de arquivo. Converte a entrada para HTML
canônico, que preserva links e trechos tachados.

| Entrada | Extensão | Conversão |
| --- | --- | --- |
| HTML | `.html`, `.htm` | Decodificado como `utf-8`, `cp1252` ou `latin1` |
| PDF | `.pdf` | PyMuPDF, página a página |
| DOCX | `.docx` | Mammoth; imagens descartadas |
| Texto | `.txt` | Cada linha vira um `<p>` |
| URL | `http://`, `https://` | `requests` com `User-Agent` de navegador, timeout de 30 s |

Um diretório pode ser passado no lugar de um arquivo. Arquivos com extensão não
suportada são ignorados com aviso; um único arquivo inválido levanta
`EntradaInvalida`.

## Extração de blocos

Coleta o texto próprio de tags de bloco (`td`, `p`, `li`, `blockquote`,
`h1`–`h4`). Blocos filhos viram blocos independentes e `<br>` quebra o bloco.
Antes disso, corrige fechamentos de tags inline órfãs, comuns em páginas antigas
do Planalto.

Cada `Bloco` traz o texto normalizado, os links `(texto, url)`, `caminho` (tags
ancestrais), `origem` e `comeca_com_riscado` — o indício de revogação.

## Segmentação

Classifica cada bloco em um tipo. Primeiro as **regras**: uma expressão regular
por tipo, e o primeiro casamento vence. Depois as **heurísticas**, que olham a
sequência inteira para corrigir ambiguidades — por exemplo, repetições do título
viram `LIXO` e um texto desconhecido entre agrupador e artigo vira
`DENOMINACAO_AGRUPADOR`.

| Tipo | Exemplo |
| --- | --- |
| `TITULO_NORMATIVA` | `LEI Nº 13.709, DE 14 DE AGOSTO DE 2018` |
| `EMENTA` | Resumo do objeto da norma |
| `PREAMBULO` / `CONSIDERANDO` | "O PRESIDENTE DA REPÚBLICA Faço saber…" |
| `AGRUPADOR` / `DENOMINACAO_AGRUPADOR` | Capítulo, seção, título e seu nome |
| `ARTIGO` / `PARAGRAFO` | `Art. 1º`, `§ 1º`, `Parágrafo único` |
| `INCISO` / `ALINEA` / `ITEM` | `I -`, `a)`, `1.` |
| `PENA` / `NOME_PENAL` | Trecho de pena e nome do tipo penal |
| `INICIO_BLOCO_ALTERACAO` / `FIM_BLOCO_ALTERACAO` | Trecho entre aspas que altera outra norma |
| `CONTINUACAO` / `ENUMERACAO` / `OMISSIS` | Continuação, enumeração e `.........` |
| `TITULO_AUTORIDADE` / `NOME_AUTORIDADE` / `LOCAL_ORIGEM` / `DATA` | Fecho da norma |
| `CAMPO_VIDE` / `FUNDAMENTO_LEGAL` | "Vide", "Vigência", "Regulamento" etc. |
| `INICIO_ANEXO` / `TEXTO_ANEXO` | Conteúdo de anexo (descartado) |
| `LIXO` / `DESCONHECIDO` | Cabeçalho, rodapé, número de página, nada casou |

O campo `incerto` do `Segmento` marca classificações de menor confiança.

## Estruturação

Converte a sequência de segmentos em árvore, com uma pilha de elementos e uma
tabela de quais filhos cada pai aceita:

| Pai | Filhos aceitos |
| --- | --- |
| `Normativa` | `Agrupador`, `Dispositivo` |
| `Agrupador` | `Agrupador`, `Dispositivo` |
| `Dispositivo` | `Dispositivo`, `BlocoAlteracao` |
| `BlocoAlteracao` | Alterações e contextos de alteração |

A prioridade é `artigo < parágrafo < inciso < alínea < item`: um inciso procura o
parágrafo ou artigo mais próximo, um parágrafo não pode ser filho de um inciso
etc.

O parâmetro `leniente` define o que fazer quando um segmento não encontra pai:
ignorar e seguir (`True`, padrão de `processar`) ou levantar
`EstruturacaoInvalida` (`False`, padrão de `estruturar`).

Ao final, textos são normalizados, notas entre parênteses vão para
`notas_status`, dispositivos tachados ou revogados/vetados recebem
`efetivo=False`, e normativas sem filhos são descartadas.

## O que é descartado

- Tudo após `INICIO_ANEXO`.
- `OMISSIS`, `TEXTO_ANEXO`, `LIXO`, `DESCONHECIDO`, `CAMPO_VIDE`, `DATA`,
  `LOCAL_ORIGEM`, `TITULO_AUTORIDADE` e `NOME_AUTORIDADE`.

# Modelo de dados

A saída é uma árvore de elementos Pydantic. A raiz é uma `Normativa`; cada nó
traz a classe concreta em `classe` e os filhos em `filhos`.

```text
Normativa
├── Ementa
├── Agrupador (capitulo)
│   └── Dispositivo (artigo)
│       └── Dispositivo (paragrafo)
│           ├── Dispositivo (inciso)
│           └── Pena
└── Agrupador (capitulo)
    └── ...
```

## Classes

| Classe | Papel | Campos próprios |
| --- | --- | --- |
| `Normativa` | Raiz | `nome`, `preambulo`, `ementa`, `origem` |
| `Agrupador` | Capítulo, seção, título… | `tipo`, `id`, `texto` |
| `Dispositivo` | Artigo, parágrafo, inciso, alínea, item | `tipo`, `id`, `texto`, `nome_penal` |
| `Ementa` | Resumo do objeto | `texto` |
| `Pena` | Pena de norma penal | `texto` |
| `BlocoAlteracao` | Trecho que altera outra norma | `filhos` |
| `AlteracaoEmenta` | Nova ementa | `texto` |
| `AlteracaoAgrupador` | Agrupador alterado | `id`, `tipo`, `texto` |
| `AlteracaoDispositivo` | Dispositivo alterado | `id`, `tipo`, `texto`, `nome_penal`, `filhos` |
| `ContextoAlteracaoAgrupador` | Agrupador citado só como contexto | `id`, `tipo`, `filhos` |
| `ContextoAlteracaoDispositivo` | Dispositivo citado só como contexto | `id`, `tipo`, `filhos` |
| `Desconhecido` | Segmento não classificado (descartado) | — |

Todos herdam `classe` e `links` de `Elemento`; os elementos modificáveis herdam
também `efetivo` e `notas_status`.

## Campos comuns

### `classe`

Discriminador do tipo concreto. Use `isinstance` para navegar com segurança:

```python
from normasbr import Agrupador, Dispositivo

for filho in normas[0].filhos:
    if isinstance(filho, Agrupador):
        print("agrupador:", filho.tipo, filho.id, filho.texto)
    elif isinstance(filho, Dispositivo):
        print("dispositivo:", filho.tipo, filho.id, filho.texto)
```

### `tipo`

Nos dispositivos: `artigo`, `paragrafo`, `inciso`, `alinea` ou `item`. Nos
agrupadores: `capitulo`, `livro`, `parte`, `secao`, `subsecao` ou `titulo`.

### `id`

Identificador dentro do tipo: `"1"`, `"1-A"`, `"unico"`, `"I"`, `"a"`. Não é
global nem estável entre versões do mesmo texto.

### `efetivo`

`False` quando o texto está tachado ou há nota de revogação ou veto. É um
indício, não verdade jurídica (veja as [limitações](../index.md#limitacoes)).

### `notas_status`

Notas retiradas do texto: `(Vide …)`, `(Revogado …)`, `(Redação dada …)`,
`(Vigência …)`, `(Regulamento)`. Quando a nota tinha link, ele vem em `url`;
caso contrário, `url` é vazio.

### `links`

Âncoras do texto original, na ordem em que aparecem. A `url` é a do documento de
origem, muitas vezes relativa (ex.: `../../Constituicao/…`); a biblioteca não a
resolve.

## Exemplo de acesso

```python
norma = normas[0]

print(norma.nome)
print(norma.ementa[0].texto if norma.ementa else "")
print(norma.preambulo)

for pilha in normasbr.procurar_dispositivos([norma], "artigo"):
    artigo = pilha[-1]
    if isinstance(artigo, normasbr.Dispositivo):
        print(artigo.id, artigo.texto[:80])
```

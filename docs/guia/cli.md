# Linha de comando

```bash
uv tool install normasbr   # ou: pip install normasbr
normasbr --help
normasbr --version
```

| Comando                | Função                                                                    |
| ---------------------- | ------------------------------------------------------------------------- |
| `ingerir`              | Converte a entrada em HTML normalizado                                    |
| `segmentar`            | Classifica e imprime cada segmento com seu tipo                           |
| `estruturar`           | Gera o YAML estruturado                                                   |
| `diff_seg`             | Compara duas saídas de `segmentar` (uso tipicamente para desenvolvimento) |
| `classificar_macrodim` | Classifica artigos via LLM e grava CSV                                    |
| `download`             | Baixa arquivos listados em um TSV                                         |

Todos aceitam arquivo, diretório ou URL, exceto os dois últimos.

## `ingerir`

```bash
normasbr ingerir l13709.htm              # imprime o HTML na tela
normasbr ingerir documentos/ -o html/    # grava <nome>.html por arquivo
```

## `segmentar`

```bash
normasbr segmentar l13709.htm > snapshot.txt
```

A saída é o formato usado pelo `diff_seg` (trecho):

```text
Arquivo: l13709.htm
TITULO_NORMATIVA       | LEI Nº 13.709, DE 14 DE AGOSTO DE 2018
EMENTA                 | Dispõe sobre a proteção de dados pessoais...
PREAMBULO              | O PRESIDENTE DA REPÚBLICA Faço saber...
ARTIGO                 | Art. 1º Esta Lei dispõe sobre o tratamento...
```

## `estruturar`

```bash
normasbr estruturar l13709.htm -o normas.yml
normasbr estruturar documentos/ -o normas.yml
```

Sem `-o`, imprime o YAML na tela. Usa `leniente=True`, igual a
`normasbr.processar`.

## `diff_seg`

Compara duas saídas de `segmentar` (uso interno, para revisar mudanças nas
heurísticas). `--janela` controla as linhas de contexto ao redor de cada
diferença:

```bash
normasbr diff_seg antes.txt depois.txt --janela 3
```

## `classificar_macrodim`

Classifica artigos por macrodimensão (acesso, execução, prestação de contas) via
LLM. Exige configuração no ambiente ou em um `.env`:

```bash
export LLM_API_BASE="https://..."
export LLM_MODEL="nome-do-modelo"
export LLM_API_KEY="..."   # opcional para servidores locais

normasbr classificar_macrodim normas.yml saida.csv
```

O CSV traz `Nome`, `Origem`, `Prompt`, `Modelo`, `Acesso`, `Execução`,
`Prestação Contas` e `Fundamentação`. Se `LLM_API_BASE` ou `LLM_MODEL` faltarem,
o comando falha com uma mensagem clara.

!!! warning "Custo e determinismo"
A classificação chama um LLM externo, tem custo e varia entre execuções. O
restante da biblioteca não usa LLM.

## `download`

Baixa os arquivos de um TSV com duas colunas separadas por tabulação: nome e
URL.

```bash
normasbr download lista.tsv pasta-de-saida/
```

Arquivos existentes são preservados. PDFs viram `<nome>.pdf`; os demais,
`<nome>.html`.

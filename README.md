# normasbr <img align="right" src="./assets/logo.svg" alt="" width="180">

[![MIT licensed](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](./pyproject.toml)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![CI](https://github.com/ipea/normasbr/workflows/CI/badge.svg)](https://github.com/ipea/normasbr/actions)
[![Docs](https://github.com/ipea/normasbr/actions/workflows/docs.yml/badge.svg)](https://ipea.github.io/normasbr/)
[![PyPi Latest Release](https://img.shields.io/pypi/v/normasbr.svg)](https://pypi.org/project/normasbr)
[![Downloads](https://static.pepy.tech/badge/normasbr)](https://pepy.tech/project/normasbr)

> ⚠️ **ATENÇÃO** ⚠️: Biblioteca ainda em estágio experimental, sem garantias de
> retrocompatibilidade entre as versões. Fixe a versão no seu projeto.

**normasbr** extrai, segmenta e estrutura normativas brasileiras (leis, decretos,
portarias, resoluções, instruções normativas) a partir de HTML, PDF, DOCX, TXT ou
URL. A saída é uma árvore em YAML/JSON com a hierarquia completa de dispositivos:
norma > agrupadores > artigos > parágrafos > incisos > alíneas > itens.

O processamento é determinístico, usando heurísticas e expressões regulares
baseadas em um corpus diverso de normativas. O resultado é adequado para
classificação, busca, RAG e análise textual de normas.

## Processamento

As etapas do processamento são:

1. **Ingestão**: normaliza HTML/PDF/DOCX/TXT para um HTML canônico;
2. **Segmentação**: extrai blocos de texto e classifica cada segmento
   (artigo, parágrafo, inciso, ementa, preâmbulo, bloco de alteração etc.);
3. **Estruturação**: monta a árvore hierárquica da normativa a partir dos segmentos;

### Formatos aceitos de entrada

| Formato | Extensão              |
| ------- | --------------------- |
| HTML    | `.html`, `.htm`       |
| PDF     | `.pdf`                |
| DOCX    | `.docx`               |
| Texto   | `.txt`                |
| URL     | `http://`, `https://` |

Arquivos com extensão desconhecida são ignorados com aviso em diretórios e
levantam `EntradaInvalida` quando passados individualmente.

### Exemplo de resultado estruturado

Cada item da lista sob a chave `normas`:

```yaml
- classe: norma
  nome: LEI COMPLEMENTAR Nº 210, DE 25 DE NOVEMBRO DE 2024
  origem: data/novas/lei-complementar-210-2024.html
  ementa:
    - classe: ementa
      efetivo: true
      texto:
        Dispõe sobre a proposição e a execução de emendas parlamentares na lei
        orçamentária anual; e dá outras providências.
  preambulo:
    "O PRESIDENTE DA REPÚBLICA Faço saber que o Congresso Nacional decreta
    e eu sanciono a seguinte Lei Complementar:"
  filhos:
    - classe: agrupador
      tipo: capitulo
      id: CAPÍTULO I
      efetivo: true
      texto: DO OBJETO
      filhos:
        - classe: dispositivo
          tipo: artigo
          id: "1"
          efetivo: true
          texto:
            Art. 1º A proposição e a execução das emendas parlamentares à despesa,
            no âmbito da lei orçamentária anual da União, observarão o disposto nesta
            Lei Complementar, nos termos dos incisos I e III do § 9º do art. 165 da Constituição
            Federal.
          links:
            - texto: incisos I
              url: ../../Constituicao/Constituicao.htm#art165§9i
            - texto: III do § 9º do art. 165 da Constituição Federal.
              url: ../../Constituicao/Constituicao.htm#art165§9iii.0
          filhos:
            - classe: dispositivo
              tipo: paragrafo
              id: unico
              efetivo: true
              texto:
                Parágrafo único. O regramento disposto nesta Lei Complementar é imperativo
                para as leis orçamentárias previstas na Constituição Federal, bem como para
                a interpretação e a aplicação dos demais instrumentos normativos sobre a
                temática.
```

## Instalação

Com [uv](https://docs.astral.sh/uv/):

```bash
uv add normasbr           # como biblioteca
uv tool install normasbr  # como comando de linha
```

Com pip:

```bash
pip install normasbr
```

Direto do repositório:

```bash
uv pip install git+https://github.com/ipea/normasbr
```

## Exemplos de Uso

```python
import normasbr

normas = normasbr.processar("lei.html")

print(normas[0].nome)
for pilha in normasbr.procurar_dispositivos(normas, "artigo"):
    print(normasbr.gerar_visualizacao_textual(pilha))
```

`processar` aceita arquivo, diretório ou URL e executa todo o pipeline. Para
gravar a saída:

```python
from pathlib import Path

Path("normas.yml").write_text(
    normasbr.formatar_normativas_yml(normas), encoding="utf-8"
)
```

E para reler:

```python
normas = normasbr.carregar_normativas("normas.yml")
```

## Linha de comando

```bash
normasbr estruturar caminho/para/lei.html -o normas.yml
normasbr estruturar caminho/para/pasta/ -o normas.yml
normasbr segmentar caminho/para/lei.pdf

# compara dois snapshots da segmentação (uso interno)
normasbr segmentar pasta/ > antes.txt
normasbr segmentar pasta/ > depois.txt
normasbr diff_seg antes.txt depois.txt --janela 2
```

## Documentação

A documentação completa está em **<https://ipea.github.io/normasbr/>**:

- [Início](https://ipea.github.io/normasbr/)
- [Pipeline](https://ipea.github.io/normasbr/conceitos/pipeline/)
- [Modelo de dados](https://ipea.github.io/normasbr/conceitos/modelo/)
- [Uso como biblioteca](https://ipea.github.io/normasbr/guia/biblioteca/)
- [Referência da API](https://ipea.github.io/normasbr/referencia/api/)

## Desenvolvimento

```bash
make setup       # cria o venv e instala as dependências
make check       # lint (ruff + basedpyright) + testes (pytest)
make format      # formata o código
make docs        # serve a documentação localmente
```

## Ideias futuras

- [x] Documentação da biblioteca;
- [x] Simplificação de uso dos componentes da biblioteca;
- [ ] Melhorias nos tratamentos de preâmbulo e ementa;
- [x] Melhorias no utilitário de classificação de normativas (ex: uso de cache e remoção da dependência do DuckDB);
- [ ] Rearquitetura das heurísticas para maior legibilidade e mantenabilidade;
- [ ] Reescrita dos trechos feitos por LLM;
- [ ] Criação de uma heurística para identificar anomalias e pontual a qualidade da estruturação;
- [ ] Melhorar identificação de normas sem efeito;
- [ ] Extração de normas dentro de anexos;
- [ ] Snapshot testing com um corpus diverso de normas;
- [ ] Identificação de referências;
- [ ] Ids/Hashes estruturais;

## Referências usadas na modelagem

- [Glossário e técnica legislativa do Congresso Nacional](https://www.congressonacional.leg.br/legislacao-e-publicacoes/glossario-tecnica-legislativa)

## Nota <a href="https://www.ipea.gov.br"><img src="./assets/ipea_logo.png" alt="Ipea" align="right" width="300"/></a>

**normasbr** é desenvolvido por uma equipe de pesquisadores do Instituto de
Pesquisa Econômica Aplicada (Ipea).

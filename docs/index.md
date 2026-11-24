# normasbr

**normasbr** extrai, segmenta e estrutura normativas brasileiras — leis,
decretos, portarias, resoluções — a partir de HTML, PDF, DOCX, TXT ou URL.
O resultado do processamento da biblioteca fica com esse formato, quando serializado
como `yaml`:

```yaml
normas:
  - classe: norma
    nome: LEI Nº 13.709, DE 14 DE AGOSTO DE 2018
    origem: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm
    ementa:
      - classe: ementa
        efetivo: true
        texto:
          Dispõe sobre a proteção de dados pessoais e altera a Lei nº 12.965,
          de 23 de abril de 2014 (Marco Civil da Internet).
        notas_status: []
        links: []
    preambulo: "O PRESIDENTE DA REPÚBLICA Faço saber que o Congresso Nacional
      decreta e eu sanciono a seguinte Lei:"
    links: []
    filhos:
      - classe: agrupador
        tipo: capitulo
        id: CAPÍTULO I
        efetivo: true
        texto: DISPOSIÇÕES PRELIMINARES
        notas_status: []
        links: []
        filhos:
          - classe: dispositivo
            tipo: artigo
            id: "1"
            efetivo: true
            texto: Art. 1º Esta Lei dispõe sobre o tratamento de dados pessoais…
            nome_penal: null
            notas_status: []
            links: []
            filhos:
              - classe: dispositivo
                tipo: paragrafo
                id: unico
                efetivo: true
                texto:
                  Parágrafo único. As normas gerais contidas nesta Lei são de
                  interesse nacional…
                nome_penal: null
                notas_status:
                  - texto: (Incluído pela Lei nº 13.853, de 2019)
                    url: ../../../_Ato2019-2022/2019/Lei/L13853.htm#art2
                links: []
                filhos: []
```

O processamento é determinístico, usando heurísticas e expressões regulares
baseadas em um corpus diverso de normativas. O resultado é reprodutível e serve
de base para classificações de texto, busca, RAG e análise textual.

!!! warning "Versão experimental"
Não há garantia de retrocompatibilidade entre versões. Fixe a versão no seu
projeto.

## Instalação

Requer Python 3.12 ou superior. Com [uv](https://docs.astral.sh/uv/):

```bash
uv add normasbr           # como biblioteca
uv tool install normasbr  # como comando de linha
```

Com pip: `pip install normasbr`.

## Uso rápido

```python
import normasbr

# HTML de uma lei no Planalto
normas = normasbr.processar(
    "https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm"
)

print(normas[0].nome)  # LEI Nº 13.709, DE 14 DE AGOSTO DE 2018
```

O mesmo vale para PDFs de normas secundárias, como a
[Portaria MDS nº 1.041/2024](https://www.gov.br/mds/pt-br/acesso-a-informacao/legislacao/portaria/portaria-mds-no-1-041-de-23-de-dezembro-de-2024/PortariaMDSn1.041de23dedezembrode2024IGDPBF.pdf).
`processar` aceita arquivo, diretório ou URL e executa o
[pipeline](conceitos/pipeline.md) completo.

Linha de comando:

```bash
normasbr estruturar caminho/para/lei.html -o normas.yml
normasbr segmentar caminho/para/portaria.pdf
```

## Limitações

O sistema cobre apenas a forma dos dispositivos e não todo o ordenamento
brasileiro. Resumo do
[relatório completo](https://github.com/ipea/normasbr/blob/main/docs/relatorio.md):

- **Anexos são descartados.** Tudo identificado como anexo é ignorado, então normas
  dentro de anexos — como a
  [Resolução 230 da ANA/2024](https://www.gov.br/ana/pt-br/legislacao/resolucoes/resolucoes-regulatorias/2024/230)
  — não são estruturadas.
- **Revogação e veto são indícios.** `efetivo=False` vem de texto tachado no
  HTML ou de nota "Revogado"/"Vetado"; não é fonte de verdade jurídica.
- **Ementa e preâmbulo são frágeis.** Não há palavra-chave nem posição fixa que
  os identifiquem sempre; normas antigas, resoluções de colegiados e documentos
  do SEI podem falhar.
- **Normas secundárias em PDF perdem qualidade.** O formato é de publicação, não
  de leitura por máquina: cabeçalhos, rodapés, numeração e assinaturas são
  ruído, e preâmbulos muito diferentes de leis e decretos podem não ter as
  âncoras textuais esperadas.
- **Cobertura maior após a [LC 95/1998](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp95.htm).**
  Normas antigas, como o
  [Decreto-Lei 200/1967](https://www.planalto.gov.br/ccivil_03/decreto-lei/del0200.htm),
  funcionam com ressalvas.
- **Sem identificadores estáveis.** `id` é local ao tipo e à norma; não há hash
  estrutural nem resolução de referências entre dispositivos.
- **Só heurísticas determinísticas.** Isso garante reprodutibilidade, mas limita
  a generalização para casos adversos.
- **`classificar_macrodim` usa LLM externo**, com custo e variação entre
  execuções. O restante da biblioteca não usa LLM.

## Nota

**normasbr** é desenvolvido por uma equipe de pesquisadores do Instituto de
Pesquisa Econômica Aplicada (Ipea).

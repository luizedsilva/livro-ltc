# Teoria de Linguagens e Compiladores — livro (Quarto)

*Da teoria à construção de um compilador para a linguagem Simples*, de Luiz Eduardo da Silva.

Livro em Quarto Book que acompanha a disciplina de Teoria de Linguagens e Compiladores: das linguagens formais e dos autômatos à construção, passo a passo, de um compilador para a linguagem Simples e da máquina virtual MVS. A versão *online* tem simuladores interativos e programas executáveis no próprio texto.

- Versão *online*: <https://luizedsilva.github.io/livro-tlc/>
- Simuladores: <https://luizedsilva.github.io/simtlc/> (repositório [simtlc](https://github.com/luizedsilva/simtlc))

## Comandos

```bash
quarto preview           # pré-visualização com recarga automática
quarto render --to html  # gera o site em _book/
quarto render --to pdf   # gera o PDF (17 × 24 cm)
quarto render --to epub  # gera o e-book
```

Cada `quarto render --to <formato>` limpa a pasta `_book/`: renderize por último o formato que quiser manter. Antes de cada renderização, `gerar-listas.py` atualiza a lista de figuras e a lista de simuladores (`chapters/lista-figuras.qmd` e `chapters/lista-simuladores.qmd`); não edite esses dois arquivos à mão.

O EPUB pode ser conferido com o [EPUBCheck](https://github.com/w3c/epubcheck):

```bash
epubcheck _book/Teoria-de-Linguagens-e-Compiladores.epub
```

A cada *push* na `main`, o GitHub Actions (`.github/workflows/publish.yml`) renderiza o HTML e publica no GitHub Pages.

### Capa

```bash
cd capa-livro-ltc && python3 gerar.py                 # capa para gráfica (170 × 240 mm)
cd capa-livro-ltc && python3 gerar.py kdp <páginas>   # capa para o Amazon KDP, com lombada
```

Os arquivos saem em `capa-livro-ltc/exportacao/`.

## Estrutura

| Arquivo | Capítulo |
|---|---|
| `index.qmd` | Prefácio |
| `chapters/dedicatoria.qmd` | Dedicatória (no PDF, em `before-body.tex`; ao alterar um texto, altere o outro) |
| `chapters/lista-*.qmd` | Listas de figuras, siglas e simuladores |
| `chapters/1-introducao.qmd` | 1. Introdução à teoria de linguagens |
| `chapters/2-compilador.qmd` | 2. Introdução aos compiladores |
| `chapters/3-fundamentos.qmd` | 3. Fundamentos matemáticos |
| `chapters/4-lexico.qmd` | 4. As linguagens regulares e a análise léxica |
| `chapters/5-sintatico.qmd` | 5. As linguagens livres de contexto e a análise sintática |
| `chapters/6-maquinas.qmd` | 6. A máquina de Turing e as máquinas virtuais |
| `chapters/7-semantico-geracao.qmd` | 7. A análise semântica e a geração de código |
| `chapters/8-execucao.qmd` | 8. O ambiente de execução e a implementação de subprogramas |
| `chapters/9-extensoes.qmd` | 9. Projetos de extensão do compilador |
| `chapters/10-sumario.qmd` | 10. Síntese |
| `chapters/11-referencias.qmd` | Referências (`chapters/referencias.bib`, estilo `abnt.csl`) |

As figuras ficam em `chapters/images/`; as capturas de tela dos simuladores, em `chapters/images/printscreen/`, e os códigos QR, em `chapters/images/qrcode/` (gerados por `gen-qrcode.sh`).

## Simuladores

Os simuladores vêm do [simtlc](https://github.com/luizedsilva/simtlc), em JavaScript puro. No HTML aparecem embutidos no texto; no PDF e no EPUB, como captura de tela, endereço e código QR.

````markdown
::: {#sim-cyk .simulacao sim="cyk" cadeia="baaba" titulo="..." url="https://luizedsilva.github.io/simtlc/cyk/" image="/printscreen/cyk.png" qrcode="/qrcode/cyk.png"}
```
S -> AB | BC
A -> BA | a
```
:::
````

- `sim`: o simulador do simtlc (`er-af`, `bombeamento`, `cyk`, `lr`, `arvore`, `mt`, `mvs`, `ativacao`); o texto do bloco de código é a entrada inicial, e os demais atributos (`cadeia`, `entrada`, `programa`, ...) são as opções do simulador.
- `url`, `image` e `qrcode`: o endereço, a captura e o código QR das versões impressas.
- O endereço do simtlc está em `simtlc-url` no `_quarto.yml`. Para testar com uma cópia local: `quarto render -M simtlc-url:http://localhost:8000/`.

Filtro: `simulacao.lua`. A pasta `p5js/` guarda os simuladores antigos, em p5.js, ainda publicados para quem tem o PDF ou um exemplar impresso com os endereços anteriores.

## Programas executáveis (jswi)

Os programas em Simples marcados com `.executavel` viram, no HTML, um editor do [jswi](https://github.com/luizedsilva/jswi) (compilador Simples + MVS), que executa o programa e mostra o código MVS gerado e a depuração instrução a instrução:

````markdown
```{.simples .executavel entrada="2"}
programa fatorial
  ...
fimprograma
```
````

- `entrada` (opcional): valores sugeridos ao leitor para os comandos `leia`.
- No PDF e no EPUB, o bloco aparece como código comum.
- No jswi, uma expressão no `escreva` precisa de parênteses: `escreva (i + j)`.

Filtro: `simples.lua`; o endereço do jswi está em `jswi-url` no `_quarto.yml`.

## Slides das aulas

A pasta `slides/` tem os slides das 11 aulas da disciplina, um arquivo por aula (`aula01-introducao.qmd` …
`aula11-extensoes.qmd`), feitos a partir dos capítulos do livro e dos slides antigos em Beamer. É um projeto
Quarto separado, no formato [reveal.js](https://quarto.org/docs/presentations/revealjs/) (HTML), com os mesmos
simuladores do simtlc e os mesmos programas executáveis do jswi do livro.

| Arquivo | Conteúdo |
| --- | --- |
| `slides/_quarto.yml` | Configuração: tamanho do slide (1280×720), tema, rodapé e os filtros `../simulacao.lua` e `../simples.lua`. |
| `slides/index.qmd` | Página inicial, com a lista das aulas e os links para os capítulos. |
| `slides/slides.scss` | Tema: cores da capa (grafite, creme e ouro), títulos, figuras, simuladores e editores do jswi. |
| `slides/jswi-reveal.html` | Ajusta os editores do jswi à escala do reveal.js. |
| `slides/images` | Link para `chapters/images`: os slides usam as figuras do livro. |
| `slides/imagens-aulas` | Figuras dos slides antigos que não estão no livro. |

Os capítulos 4 e 5 ocupam duas aulas cada, e o capítulo 6 também: a aula 3 trata das cadeias e dos autômatos
finitos e a 4, das expressões regulares e da análise léxica; a 5, das linguagens livres de contexto e a 6, da
análise sintática; a 7, da máquina de Turing e da decidibilidade e a 8, da Máquina Virtual Simples.

Para gerar, rode os comandos **na pasta do livro**, não dentro de `slides/`:

```bash
quarto render slides                          # todas as aulas em slides/_site/
quarto render slides/aula03-automatos-finitos.qmd   # só uma aula
quarto preview slides                         # com atualização automática
```

Na apresentação, `F` põe em tela cheia, `S` abre as notas do apresentador e `M` abre o menu com a lista dos
slides. Os simuladores entram como no livro, com `::: {.simulacao sim="..."}`; os programas, com
`{.simples .executavel}` (a classe `.alto` dá mais altura ao editor). Os slides de seção usam
`# Título {background-color="#2b2d31"}`; definições e teoremas, `::: {.definicao}` e `::: {.teorema}`.

No GitHub, o workflow gera os slides depois do livro e os copia para `_book/slides`; por isso eles ficam em
`…/livro-tlc/slides/`.

## Outros arquivos

- `simples.xml` e `mvs.xml`: realce de sintaxe da linguagem Simples e da MVS.
- `quebra.lua`: `<br />` dentro de tabelas vira quebra de linha no PDF.
- `tables-rules.lua`: linhas verticais e horizontais nas tabelas do PDF.
- `styles.css`, `include-in-header.tex` e `before-body.tex`: aparência do HTML e do PDF.

## Licença

Este livro está licenciado sob a [Creative Commons Atribuição-NãoComercial-CompartilhaIgual 4.0 Internacional (CC BY-NC-SA 4.0)](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.pt-br). O uso comercial por terceiros, incluindo a venda do livro, não é permitido sem autorização do autor. Veja o arquivo [LICENSE](LICENSE).

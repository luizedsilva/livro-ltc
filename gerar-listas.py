#!/usr/bin/env python3
"""Gera a lista de figuras e a lista de simuladores do livro.

Executado automaticamente pelo Quarto antes de cada renderização
(project: pre-render, em _quarto.yml). Também pode ser executado à mão:

    python3 gerar-listas.py

Fontes consultadas, na ordem dos capítulos de _quarto.yml:

- figuras: imagens com rótulo, no formato ![legenda](caminho){#fig-... };
- simuladores: blocos ::: {#sim-... .simulacao titulo="..." url="..."}
  e figuras que trazem o atributo simulador="URL".

Os arquivos gerados só são regravados quando o conteúdo muda, para não
disparar um ciclo de renderizações no quarto preview.
"""

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
BASE_URL = "https://luizedsilva.github.io/livro-tlc"
SAIDA_FIGURAS = RAIZ / "chapters" / "lista-figuras.qmd"
SAIDA_SIMULADORES = RAIZ / "chapters" / "lista-simuladores.qmd"

AVISO = (
    "<!-- Arquivo gerado por gerar-listas.py. Não edite à mão: "
    "as alterações serão perdidas na próxima renderização. -->\n\n"
)

RE_TITULO = re.compile(r"^#\s+(.+?)\s*(\{[^}]*\})?\s*$")
RE_FIGURA = re.compile(r"!\[(.*)\]\(([^)\s]+)\)\{([^}]*#fig-[^}]*)\}")
RE_SIMULACAO = re.compile(r"^:::\s*\{([^}]*\.simulacao[^}]*)\}")
RE_ATRIBUTO = re.compile(r'([\w-]+)="([^"]*)"')
RE_ID = re.compile(r"#([\w-]+)")


def capitulos():
    """Arquivos de capítulo listados em _quarto.yml, na ordem do livro."""
    yml = (RAIZ / "_quarto.yml").read_text(encoding="utf-8")
    bloco = yml.split("chapters:", 1)[1]
    arquivos = []
    for linha in bloco.splitlines()[1:]:
        m = re.match(r"\s*-\s*(\S+\.qmd)\s*$", linha)
        if m:
            arquivos.append(m.group(1))
        elif linha.strip() and not linha.startswith(" "):
            break
    return arquivos


def sem_codigo(linhas):
    """Devolve (número, linha) fora dos blocos de código cercados."""
    dentro = False
    for n, linha in enumerate(linhas, 1):
        if linha.lstrip().startswith("```"):
            dentro = not dentro
            continue
        if not dentro:
            yield n, linha


def absoluta(url):
    if re.match(r"^https?://", url):
        return url
    return BASE_URL + "/" + url.lstrip("/")


def coletar():
    figuras = []      # (capítulo, rótulo, legenda)
    simuladores = []  # (capítulo, arquivo, âncora, título, url)
    vistos = set()
    numero = 0
    for arq in capitulos():
        caminho = RAIZ / arq
        if not caminho.exists() or caminho.name.startswith("lista-"):
            continue
        linhas = caminho.read_text(encoding="utf-8").splitlines()
        m = RE_TITULO.match(linhas[0]) if linhas else None
        if not m:
            continue
        attrs = m.group(2) or ""
        if ".unnumbered" in attrs:
            continue
        numero += 1
        sec = RE_ID.search(attrs)
        cap = {
            "numero": numero,
            "titulo": m.group(1),
            "sec": sec.group(1) if sec else None,
        }
        for _, linha in sem_codigo(linhas):
            for f in RE_FIGURA.finditer(linha):
                legenda, bruto = f.group(1).strip(), f.group(3)
                rotulo = RE_ID.search(bruto).group(1)
                figuras.append((cap, rotulo, legenda))
                extra = dict(RE_ATRIBUTO.findall(bruto))
                if "simulador" in extra:
                    titulo = legenda.rstrip(".")
                    simuladores.append(
                        (cap, Path(arq).name, rotulo, titulo, extra["simulador"]))
            s = RE_SIMULACAO.match(linha.strip())
            if s:
                bruto = s.group(1)
                extra = dict(RE_ATRIBUTO.findall(bruto))
                ident = RE_ID.search(bruto)
                url = absoluta(extra.get("url", ""))
                if url in vistos:
                    continue
                vistos.add(url)
                simuladores.append((
                    cap, Path(arq).name, ident.group(1) if ident else "",
                    extra.get("titulo", "Simulador"), url))
    return figuras, simuladores


def ref_capitulo(cap, arq):
    # Com a âncora do capítulo, o link funciona também no EPUB (simulacao.lua o
    # converte em "#sec-..." fora do HTML).
    if cap["sec"]:
        return f"[{cap['numero']}]({arq}#{cap['sec']})"
    return f"[{cap['numero']}]({arq})"


def gerar_figuras(figuras):
    partes = [AVISO, "# Lista de figuras {.unnumbered}\n\n"]
    partes.append(
        "::: {.content-visible when-format=\"pdf\"}\n"
        "```{=latex}\n\\makeatletter\n\\@starttoc{lof}\n\\makeatother\n```\n"
        ":::\n\n"
        "::: {.content-visible unless-format=\"pdf\"}\n"
    )
    atual = None
    for cap, rotulo, legenda in figuras:
        if cap is not atual:
            atual = cap
            partes.append(
                f"\n## Capítulo {cap['numero']}: {cap['titulo']} "
                "{.unnumbered .unlisted}\n\n")
        partes.append(f"- @{rotulo}: {legenda}\n")
    partes.append("\n:::\n")
    return "".join(partes)


def gerar_simuladores(simuladores):
    partes = [AVISO, "# Lista de simuladores {.unnumbered}\n\n"]
    partes.append(
        "Os simuladores e ambientes interativos a seguir acompanham o texto "
        "e funcionam diretamente no navegador, sem instalação. Na versão "
        "*online* do livro, os simuladores aparecem incorporados às páginas; "
        "na versão impressa, podem ser acessados pelos endereços indicados.\n\n"
    )
    partes.append("| Simulador | Cap. | Endereço |\n")
    partes.append("|:-----------------|:--:|:-------------------|\n")
    for cap, arq, ancora, titulo, url in simuladores:
        nome = f"[{titulo}]({arq}#{ancora})" if ancora else titulo
        partes.append(f"| {nome} | {ref_capitulo(cap, arq)} | <{url}> |\n")
    return "".join(partes)


def gravar(caminho, conteudo):
    if caminho.exists() and caminho.read_text(encoding="utf-8") == conteudo:
        return False
    caminho.write_text(conteudo, encoding="utf-8")
    return True


def main():
    figuras, simuladores = coletar()
    for caminho, conteudo in (
        (SAIDA_FIGURAS, gerar_figuras(figuras)),
        (SAIDA_SIMULADORES, gerar_simuladores(simuladores)),
    ):
        estado = "atualizado" if gravar(caminho, conteudo) else "sem alterações"
        print(f"{caminho.relative_to(RAIZ)}: {estado}")
    print(f"{len(figuras)} figuras, {len(simuladores)} simuladores")


if __name__ == "__main__":
    main()

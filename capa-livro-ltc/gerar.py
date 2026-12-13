#!/usr/bin/env python3
"""Gera a capa: capa.html (fontes embutidas), PDF de impressão e PNGs.
Uso:  python3 gerar.py                 # capa para gráfica (170 x 240 mm)
      python3 gerar.py kdp <páginas>   # capa para o Amazon KDP (6,69" x 9,61")
      python3 gerar.py kdp largura=14.213
                                       # capa com a largura total (pol) que o
                                       # KDP informa no pré-visualizador
Mesma estrutura das capas dos livros Programação Lógica com Prolog e
Algoritmos (capa-livro-alg/gerar.py): verso, lombada e frente lado a lado; a
frente tem um painel escuro com uma ilustração, aqui um autômato finito que
reconhece identificadores e números, como na análise léxica.
A lombada é calculada para papel branco com miolo preto e branco; se a
gráfica ou o KDP pedirem outra largura, ajuste LOMBADA ou informe largura=...
"""
import base64, math, pathlib, subprocess, html, sys, tempfile, re

AQUI = pathlib.Path(__file__).resolve().parent
OUT = AQUI / "exportacao"
OUT.mkdir(exist_ok=True)

LARG, ALT = 170, 240  # mm, tamanho do livro (frente)
LOMBADA = 26          # mm, para a gráfica (460 p. em offset 75 g): confirme com ela

# ---------------- Fontes embutidas ----------------
FONTES = [
    ("EB Garamond", "normal", "/usr/share/fonts/woff/ebgaramond/EBGaramond12-Regular.woff", "woff"),
    ("EB Garamond", "italic", "/usr/share/fonts/woff/ebgaramond/EBGaramond12-Italic.woff", "woff"),
    ("EB Garamond SC", "normal", "/usr/share/fonts/woff/ebgaramond/EBGaramondSC12-Regular.woff", "woff"),
    ("DejaVu Sans Mono", "normal", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "truetype"),
]
css = []
for fam, estilo, arq, fmt in FONTES:
    b64 = base64.b64encode(pathlib.Path(arq).read_bytes()).decode()
    mime = "font/woff" if fmt == "woff" else "font/ttf"
    css.append(f'@font-face{{font-family:"{fam}";font-style:{estilo};font-weight:400;'
               f'src:url(data:{mime};base64,{b64}) format("{fmt}");}}')

# ---------------- Autômato ----------------
FUNDO2 = "#383b41"
CREME, OURO, CINZA = "#f3eee3", "#b8924a", "#a3a6ad"
R = 7.0             # raio dos estados

svg = [f'<defs><marker id="seta" viewBox="0 0 6 6" refX="5.4" refY="3" markerWidth="5" '
       f'markerHeight="5" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="{CINZA}"/></marker></defs>']


def mono(x, y, t, cor=CREME, tam=3.6, anc="middle"):
    return (f'<text x="{x:.2f}" y="{y + tam * 0.36:.2f}" text-anchor="{anc}" font-family="DejaVu Sans Mono" '
            f'font-size="{tam}" fill="{cor}" xml:space="preserve">{html.escape(t)}</text>')


def rotulo(x, y, t, anc="middle", cor=OURO):
    return (f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anc}" font-family="EB Garamond" font-style="italic" '
            f'font-size="4.2" fill="{cor}">{html.escape(t)}</text>')


E = {"q0": (34, 82), "q1": (84, 52), "q2": (84, 112), "q3": (122, 112), "q4": (156, 112)}
FINAIS = {"q1", "q2", "q4"}

for nome, (x, y) in E.items():
    svg.append(f'<circle cx="{x}" cy="{y}" r="{R}" fill="{FUNDO2}" stroke="{OURO}" stroke-width=".35"/>')
    if nome in FINAIS:
        svg.append(f'<circle cx="{x}" cy="{y}" r="{R - 1.3}" fill="none" stroke="{OURO}" stroke-width=".35"/>')
    svg.append(mono(x, y, nome))


def transicao(a, b, t, lado=1):
    """Seta reta de a para b, com o rótulo ao lado do meio."""
    (x0, y0), (x1, y1) = E[a], E[b]
    d = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    p0 = (x0 + ux * R, y0 + uy * R)
    p1 = (x1 - ux * (R + .6), y1 - uy * (R + .6))
    svg.append(f'<path d="M{p0[0]:.2f},{p0[1]:.2f} L{p1[0]:.2f},{p1[1]:.2f}" stroke="{CINZA}" '
               f'stroke-width=".35" fill="none" marker-end="url(#seta)"/>')
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -uy * lado, ux * lado        # normal (lado=1: à esquerda do sentido da seta)
    if t == ".":   # o ponto decimal, em fonte de código, para ser visto
        svg.append(mono(mx + nx * 3.6, my + ny * 3.6, t, OURO, 5))
    else:
        svg.append(rotulo(mx + nx * 4.2, my + ny * 4.2 + 1.4, t))


def laco(e, t, em_cima=True):
    """Transição de um estado para ele mesmo."""
    x, y = E[e]
    s = -1 if em_cima else 1
    a1, a2 = math.radians(-115 if em_cima else 115), math.radians(-65 if em_cima else 65)
    p1 = (x + R * math.cos(a1), y + R * math.sin(a1))
    p2 = (x + (R + .6) * math.cos(a2), y + (R + .6) * math.sin(a2))
    c1 = (p1[0] - 6, y + s * (R + 14))
    c2 = (p2[0] + 6, y + s * (R + 14))
    svg.append(f'<path d="M{p1[0]:.2f},{p1[1]:.2f} C{c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f} '
               f'{p2[0]:.2f},{p2[1]:.2f}" stroke="{CINZA}" stroke-width=".35" fill="none" '
               f'marker-end="url(#seta)"/>')
    svg.append(rotulo(x, y + s * (R + 13.5) + (0 if em_cima else 3), t))


# entrada no estado inicial
x0, y0 = E["q0"]
svg.append(f'<path d="M{x0 - R - 14},{y0} L{x0 - R - .6},{y0}" stroke="{CINZA}" stroke-width=".35" '
           f'fill="none" marker-end="url(#seta)"/>')
transicao("q0", "q1", "letra", lado=-1)
transicao("q0", "q2", "dígito")
transicao("q2", "q3", ".", lado=-1)
transicao("q3", "q4", "dígito", lado=-1)
laco("q1", "letra, dígito")
laco("q2", "dígito", em_cima=False)
laco("q4", "dígito", em_cima=False)
# o que cada estado final reconhece
x, y = E["q1"]
svg.append(rotulo(x + R + 4, y + 1.4, "identificador", "start", CINZA))
x, y = E["q2"]
svg.append(rotulo(x - R - 4, y + 1.4, "inteiro", "end", CINZA))
x, y = E["q4"]
svg.append(rotulo(x, y - R - 3, "real", "middle", CINZA))

modelo = (AQUI / "capa-modelo.html").read_text()
pagina = (modelo.replace("/*FONTES*/", "\n".join(css))
                .replace("<!--ILUSTRACAO-->", "\n        ".join(svg)))

# ---------------- Capa para o Amazon KDP ----------------
if len(sys.argv) > 1 and sys.argv[1] == "kdp":
    largura_kdp = None
    args = sys.argv[2:]
    for a in list(args):
        if a.startswith("largura="):
            largura_kdp = float(a.split("=", 1)[1])
            args.remove(a)
    if not args and not largura_kdp:
        sys.exit("Informe o número de páginas: python3 gerar.py kdp <páginas>")
    paginas = int(args[0]) if args else 0
    POL = 25.4
    larg_mm, alt_mm = 6.69 * POL, 9.61 * POL     # tamanho do livro no KDP
    sangria_mm = 0.125 * POL
    lombada_mm = paginas * 0.002252 * POL        # papel branco, miolo preto e branco
    if largura_kdp:                              # largura total dada pelo KDP
        lombada_mm = (largura_kdp - 2 * 6.69 - 2 * 0.125) * POL
    # O desenho foi feito para LARG mm de largura: amplia tudo na mesma escala.
    k = larg_mm / LARG
    total_w = 2 * larg_mm + lombada_mm + 2 * sangria_mm
    total_h = alt_mm + 2 * sangria_mm
    extra = f"""
:root {{ --altura: {alt_mm / k:.3f}mm; --lombada: {lombada_mm / k:.3f}mm; --sangria: {sangria_mm / k:.3f}mm; }}
@page {{ size: {total_w:.3f}mm {total_h:.3f}mm; margin: 0; }}
.capa {{ transform: scale({k:.6f}); transform-origin: 0 0; }}
/* o KDP imprime o código de barras do ISBN no canto inferior direito do verso */
.verso .isbn {{ display: none; }}
"""
    pagina_kdp = re.sub(r"@page \{ size: [^;]*;", "@page {", pagina).replace("</style>", extra + "</style>")
    with tempfile.TemporaryDirectory() as tmp:
        arq = pathlib.Path(tmp) / "capa-kdp.html"
        arq.write_text(pagina_kdp)
        pdf = OUT / "kdp-capa-completa.pdf"
        subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", arq.as_uri()], check=True, capture_output=True)
    # O Chrome arredonda o tamanho da página a 1/96"; o KDP confere a medida
    # exata, então a página é reescalada para o tamanho calculado.
    from pypdf import PdfReader, PdfWriter
    leitor = PdfReader(pdf)
    escritor = PdfWriter()
    for pg in leitor.pages:
        pg.scale_to(total_w / POL * 72, total_h / POL * 72)
        escritor.add_page(pg)
    with open(pdf, "wb") as f:
        escritor.write(f)
    print(f"{paginas} páginas, lombada {lombada_mm:.2f} mm; "
          f"capa {total_w / POL:.3f} x {total_h / POL:.3f} pol -> {pdf.name}")
    sys.exit()

(AQUI / "capa.html").write_text(pagina)

# ---------------- PDF de impressão (capa completa, com sangria) ----------------
pdf = OUT / "capa-completa-impressao.pdf"
subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf}", (AQUI / "capa.html").as_uri()],
               check=True, capture_output=True)

# ---------------- PNGs ----------------
DPI = 300
mm = lambda v: round(v / 25.4 * DPI)
# capa completa 300 dpi
subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-singlefile", str(pdf),
                str(OUT / "capa-completa-300dpi")], check=True)
# frente sem sangria (para e-book e divulgação): começa depois do verso e da lombada
x0 = 3 + LARG + LOMBADA
subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-singlefile",
                "-x", str(mm(x0)), "-y", str(mm(3)), "-W", str(mm(LARG)), "-H", str(mm(ALT)),
                str(pdf), str(OUT / "frente-300dpi")], check=True)
alt_ebook = round(1600 * ALT / LARG)
subprocess.run(["magick", str(OUT / "frente-300dpi.png"), "-resize", f"1600x{alt_ebook}!",
                "-quality", "92", str(OUT / f"ebook-capa-1600x{alt_ebook}.jpg")], check=True)
# capa.png do livro: capa do site (HTML) e do EPUB, em _quarto.yml
subprocess.run(["magick", str(OUT / "frente-300dpi.png"), "-resize", "1600x",
                str(AQUI.parent / "capa.png")], check=True)
print("ok")

#!/bin/bash
# Gera os PNG das figuras TikZ (200 dpi) em chapters/images.
# Uso: ./gera.sh [figura ...]   (sem argumentos, gera todas)
cd "$(dirname "$0")" || exit 1
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
figs=${@:-$(ls *.tex | grep -v '^estilo.tex$' | sed 's/\.tex$//')}
for f in $figs; do
    pdflatex -interaction=nonstopmode -output-directory "$TMP" "$f.tex" > /dev/null \
        || { echo "erro em $f (veja $TMP/$f.log)"; exit 1; }
    pdftoppm -png -r 200 -singlefile "$TMP/$f.pdf" "../$f"
    echo "ok $f"
done

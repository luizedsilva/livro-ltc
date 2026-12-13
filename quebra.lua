-- Quebra de linha <br> (ou <br />, que o EPUB exige) dentro de tabelas: \newline no PDF.
function RawInline(el)
  if el.format == "html" and el.text:match("^<br%s*/?>$") then
    if FORMAT:match("latex") then
      return pandoc.RawInline("latex", "\\newline")
    end
  end
end

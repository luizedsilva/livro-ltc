-- =========================================================
-- Filtro: simples.lua
-- Programas na linguagem Simples executáveis no navegador, com o jswi
-- (compilador Simples + máquina virtual MVS: https://github.com/luizedsilva/jswi).
--
-- Uso no .qmd:
--
--   ```{.simples .executavel entrada="12 30"}
--   programa soma
--       inteiro x y
--   inicio
--       leia x
--       leia y
--       escreva "Soma: " (x + y)
--   fimprograma
--   ```
--
-- Atributos (todos opcionais):
--   entrada  valores já fornecidos aos comandos leia, separados por espaço.
--            Sem ele, cada leia é digitado no terminal da página.
--   altura   altura do editor (CSS), por exemplo "14em"
--   layout   "inline" (editor e terminal empilhados, o padrão) ou "page"
--            (lado a lado, usado nos slides). O padrão do documento pode ser
--            dado em "jswi-layout" (_quarto.yml).
--
-- HTML: o bloco vira um editor com os botões Executar, Depurar, Depuração MVS,
--   Código MVS e o terminal.
-- PDF/EPUB/DOCX (formatos sem JavaScript): o código é impresso com realce de
--   sintaxe (simples.xml), seguido da entrada sugerida, se houver.
-- Um bloco {.simples} sem .executavel é só código com realce, em todos os formatos.
--
-- O jswi é carregado do endereço em "jswi-url" (_quarto.yml).
-- =========================================================

local JSWI_DEFAULT = "https://luizedsilva.github.io/jswi/"
local CODEMIRROR = "https://cdn.jsdelivr.net/npm/codemirror@5.65.18/"
local jswi_url = JSWI_DEFAULT
local jswi_layout = ""
local header_added = false

local function read_meta(meta)
  if meta["jswi-url"] then
    jswi_url = pandoc.utils.stringify(meta["jswi-url"])
    if not jswi_url:match("/$") then jswi_url = jswi_url .. "/" end
  end
  if meta["jswi-layout"] then
    jswi_layout = pandoc.utils.stringify(meta["jswi-layout"])
  end
  return meta
end

local function add_header()
  if header_added then return end
  header_added = true
  local lib = jswi_url .. "lib/"
  quarto.doc.include_text("in-header", table.concat({
    '<link rel="stylesheet" href="' .. CODEMIRROR .. 'lib/codemirror.css">',
    '<link rel="stylesheet" href="' .. lib .. 'jsimples.css">',
    '<script src="' .. CODEMIRROR .. 'lib/codemirror.js"></script>',
    '<script src="' .. CODEMIRROR .. 'addon/mode/simple.js"></script>',
    '<script src="' .. lib .. 'simples.js"></script>',
    '<script src="' .. lib .. 'mvs.js"></script>',
    '<script src="' .. lib .. 'instructions.js"></script>',
    '<script src="' .. lib .. 'jsimples.js"></script>',
    '<script>document.addEventListener("DOMContentLoaded", function () {',
    '  if (window.JSimples) JSimples.autoMount(".jsimples");',
    '});</script>',
  }, "\n"))
end

local function escape_html(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

local function code_block(el)
  if not (el.classes:includes("simples") and el.classes:includes("executavel")) then
    return nil
  end

  local entrada = el.attributes["entrada"] or ""
  local altura = el.attributes["altura"] or ""
  local layout = el.attributes["layout"] or jswi_layout
  local clean = pandoc.CodeBlock(el.text, pandoc.Attr(el.identifier or "", { "simples" }, {}))

  if quarto.doc.is_format("html:js") then
    add_header()
    -- A entrada sugerida NÃO vai para data-inputs (que o jswi consumiria sozinho):
    -- cada `leia` é digitado pelo leitor no terminal; a sugestão aparece abaixo do editor.
    local attrs = ""
    if altura ~= "" then attrs = attrs .. ' data-height="' .. escape_html(altura) .. '"' end
    if layout ~= "" then attrs = attrs .. ' data-layout="' .. escape_html(layout) .. '"' end
    local id = ""
    if el.identifier and el.identifier ~= "" then id = ' id="' .. escape_html(el.identifier) .. '"' end
    -- O código vai como texto: o jswi o lê com textContent e monta o editor.
    -- Sem JavaScript, o <pre> continua legível.
    -- outras classes do bloco (por exemplo .alto, nos slides) passam para o editor
    local classes = "jsimples"
    for _, c in ipairs(el.classes) do
      if c ~= "simples" and c ~= "executavel" then classes = classes .. " " .. c end
    end
    local html = '<div class="' .. escape_html(classes) .. '"' .. id .. attrs .. '><pre>' .. escape_html(el.text) .. '</pre></div>'
    if entrada ~= "" then
      html = html .. '\n<p class="jsimples-entrada"><em>Experimente digitar:</em> <code>'
        .. escape_html(entrada) .. '</code></p>'
    end
    return pandoc.RawBlock("html", html)
  end

  -- Formatos impressos: código com realce + entrada sugerida.
  local blocks = { clean }
  if entrada ~= "" then
    table.insert(blocks, pandoc.Para({
      pandoc.Emph({ pandoc.Str("Entrada:") }), pandoc.Space(), pandoc.Code(entrada)
    }))
  end
  return blocks
end

return {
  { Meta = read_meta },
  { CodeBlock = code_block }
}

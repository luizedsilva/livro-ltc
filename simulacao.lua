-- =========================
-- Filtro: simulacao.lua (ajustado)
-- =========================

local document_meta = {}

-- Simuladores embutidos (simtlc: https://github.com/luizedsilva/simtlc).
-- Uma div .simulacao com o atributo sim="er-af" vira, no HTML, o simulador dentro da
-- página, em vez do iframe; o bloco de código dentro da div é a entrada inicial:
--
--   ::: {#sim-er-af .simulacao sim="er-af" cadeia="0101" titulo="..." url="..." ...}
--   ```
--   (0|1)*01
--   ```
--   :::
--
-- Um bloco de código {.simtlc sim="er-af"} no meio do texto também vira simulador no
-- HTML; nos formatos impressos ele continua um bloco de código.
-- Os demais atributos (cadeia, etapa, texto, ...) passam ao simulador como data-*.
-- O endereço do simtlc vem de "simtlc-url" (_quarto.yml).
local SIMTLC_DEFAULT = "https://luizedsilva.github.io/simtlc/"
local simtlc_url = nil
local simtlc_loaded = {}
local SIMTLC_SKIP = { titulo = true, url = true, height = true, image = true, qrcode = true, sim = true }
-- scripts de que cada simulador depende, carregados antes dele
local SIMTLC_DEPS = { bombeamento = { "er-af" } }

local function escape_html(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

local function simtlc_header(sim)
  if simtlc_loaded[sim] then return end
  for _, dep in ipairs(SIMTLC_DEPS[sim] or {}) do simtlc_header(dep) end
  local base = simtlc_url
  if not base then
    base = SIMTLC_DEFAULT
    if document_meta["simtlc-url"] then
      base = pandoc.utils.stringify(document_meta["simtlc-url"])
    end
    if not base:match("/$") then base = base .. "/" end
    simtlc_url = base
  end
  local parts = {}
  if next(simtlc_loaded) == nil then
    table.insert(parts, '<link rel="stylesheet" href="' .. base .. 'lib/simtlc.css">')
    table.insert(parts, '<script src="' .. base .. 'lib/simtlc.js"></script>')
    table.insert(parts, '<script>document.addEventListener("DOMContentLoaded", function () {'
      .. ' if (window.SimTLC) SimTLC.autoMount(); });</script>')
  end
  simtlc_loaded[sim] = true
  table.insert(parts, '<script src="' .. base .. 'lib/' .. sim .. '.js"></script>')
  quarto.doc.include_text("in-header", table.concat(parts, "\n"))
end

-- <div class="simtlc" data-sim="..."> com a entrada num <pre>; sem JavaScript, o <pre>
-- continua legível.
local function simtlc_html(sim, text, attributes, ident)
  simtlc_header(sim)
  local attrs = ' data-sim="' .. escape_html(sim) .. '"'
  for k, v in pairs(attributes) do
    if not SIMTLC_SKIP[k] then
      attrs = attrs .. ' data-' .. escape_html(k) .. '="' .. escape_html(v) .. '"'
    end
  end
  local id = (ident and ident ~= "") and (' id="' .. escape_html(ident) .. '"') or ""
  return '<div class="simtlc"' .. id .. attrs .. '><pre>' .. escape_html(text) .. '</pre></div>'
end

local BASE_URL = "https://luizedsilva.github.io/livro-ltc"
local BASE_IMAGES = "chapters/images"

local function resolve_url(url)
  if url == nil or url == "" then
    return ""
  end

  -- Se já for uma URL absoluta, mantém como está
  if url:match("^https?://") then
    return url
  end

  -- Se for relativa, acrescenta a URL base
  return BASE_URL .. "/" .. url:gsub("^/", "")
end

local function file_exists(path)
  if path == nil or path == "" then return false end
  local f = io.open(path, "r")
  if f then
    f:close()
    return true
  end
  return false
end

-- Captura metadados
local function get_metadata(meta)
  document_meta = meta
  return meta
end

-- =========================
-- PROCESSAMENTO DAS SIMULAÇÕES
-- =========================
local function process_div(el)
  if not el.classes:includes("simulacao") then
    return nil
  end

  local function get_attr_or_meta(name)
    local val = el.attributes[name]

    if (val == nil or val == "") then
      local meta_key = "app-" .. name
      if document_meta[meta_key] then
        val = pandoc.utils.stringify(document_meta[meta_key])
      end
    end

    return val or ""
  end

  local url    = get_attr_or_meta("url")
  url = resolve_url(url)
  local height = get_attr_or_meta("height")
  if height == "" then height = "400" end
  local imagem = get_attr_or_meta("image")
  imagem = BASE_IMAGES ..  imagem
  local qrcode = get_attr_or_meta("qrcode")
  qrcode = BASE_IMAGES ..  qrcode
  local titulo = el.attributes["titulo"] or ""
  local ident  = el.identifier or ""
  local legenda = titulo ~= "" and ("Simulador: " .. titulo) or "Visualização da aplicação interativa"

  -- =========================
  -- HTML
  -- =========================
  -- "revealjs" (slides das aulas, em slides/) também é HTML
  if FORMAT:match("html") or FORMAT:match("revealjs") then
    local sim = el.attributes["sim"]
    if sim and sim ~= "" then
      local text = ""
      for _, b in ipairs(el.content) do
        if b.t == "CodeBlock" then text = b.text break end
      end
      local cap = titulo ~= "" and string.format('<p class="simulacao-titulo">%s</p>', legenda) or ""
      return pandoc.RawBlock("html", '<div class="simulacao-container">'
        .. simtlc_html(sim, text, el.attributes, ident) .. cap .. '</div>')
    end
    if url ~= "" then
      local id_attr = ident ~= "" and string.format(' id="%s"', ident) or ""
      local cap = titulo ~= "" and string.format('<p class="simulacao-titulo">%s</p>', legenda) or ""
      local html = string.format(
        '<div class="simulacao-container"%s><iframe src="%s" width="100%%" height="%s" style="border:none;"></iframe>%s</div>',
        id_attr, url, height, cap
      )
      return pandoc.RawBlock("html", html)
    else
      return pandoc.Para({pandoc.Emph(pandoc.Str("Simulação não disponível."))})
    end
  end

  -- =========================
  -- PDF (LaTeX)
  -- =========================
  if FORMAT:match("latex") then
    local latex = ""

    if imagem ~= "" then
      latex = latex .. "\\begin{figure}[H]\n\\centering\n"
      latex = latex .. "\\fbox{\\includegraphics[width=0.6\\textwidth]{" .. imagem .. "}}\n"
      latex = latex .. "\\caption{" .. legenda .. "}\n"
      if ident ~= "" then
        latex = latex .. "\\label{" .. ident .. "}\n"
      end
      latex = latex .. "\\end{figure}\n"
    end

    if url ~= "" then
      latex = latex .. "\\begin{tcolorbox}[enhanced jigsaw, title=Acesso Interativo]\n"
      latex = latex .. "Acesse a simulação em:\\par\\smallskip\n"
      latex = latex .. "\\small\\url{" .. url .. "}\n"

      if qrcode ~= "" and file_exists(qrcode) then
         latex = latex .. "\\begin{center}\\includegraphics[width=3cm]{" .. qrcode .. "}\\end{center}\n"
      end

      latex = latex .. "\\end{tcolorbox}\n"
    end

    return pandoc.RawBlock("latex", latex)
  end

  -- =========================
  -- EPUB
  -- =========================
  if FORMAT:match("epub") then
    local blocks = {}

    if imagem ~= "" then
      table.insert(blocks,
        pandoc.Para({pandoc.Image({pandoc.Str("Simulação")}, imagem)})
      )
    end

    if url ~= "" then
      table.insert(blocks,
        pandoc.Para({
          pandoc.Str("Acesse: "),
          pandoc.Link(pandoc.Str(url), url)
        })
      )

      if qrcode ~= "" and file_exists(qrcode) then
        table.insert(blocks,
          pandoc.Para({
            pandoc.Image({pandoc.Str("QR")}, qrcode, "", {width="100px"})
          })
        )
      end
    end

    return pandoc.Div(blocks, pandoc.Attr(ident))
  end

  -- =========================
  -- DOCX (AJUSTADO PROFISSIONAL)
  -- =========================
  if FORMAT:match("docx") then
    local blocks = {}

    -- Título estilo "caixa"
    table.insert(blocks,
      pandoc.Para(
        {pandoc.Strong(pandoc.Str("Simulação Interativa"))}
      )
    )

    -- Linha separadora
    table.insert(blocks,
      pandoc.Para({pandoc.Str("------------------------------")})
    )

    -- Imagem
    if imagem ~= "" then
      table.insert(blocks,
        pandoc.Para({
          pandoc.Image({pandoc.Str("Visualização")}, imagem)
        })
      )
    end

    -- Link
    if url ~= "" then
      table.insert(blocks,
        pandoc.Para({
          pandoc.Str("Acesse: "),
          pandoc.Link(pandoc.Str(url), url)
        })
      )
    end

    -- QR Code
    if qrcode ~= "" and file_exists(qrcode) then
      table.insert(blocks,
        pandoc.Para({
          pandoc.Image({pandoc.Str("QR Code")}, qrcode, "", {width="120px"})
        })
      )
    end

    -- Linha inferior
    table.insert(blocks,
      pandoc.Para({pandoc.Str("------------------------------")})
    )

    return pandoc.Div(blocks, pandoc.Attr(ident))
  end

  return nil
end

-- =========================
-- CORREÇÃO DE CÓDIGO (ANTI-CENTRALIZAÇÃO DOCX)
-- =========================
function CodeBlock(el)
  if el.classes:includes("simtlc") then
    local sim = el.attributes["sim"] or ""
    if (FORMAT:match("html") or FORMAT:match("revealjs")) and sim ~= "" then
      return pandoc.RawBlock("html", simtlc_html(sim, el.text, el.attributes, el.identifier))
    end
    return pandoc.CodeBlock(el.text, pandoc.Attr(el.identifier or "", {}, {}))
  end
  return pandoc.CodeBlock(
    el.text,
    pandoc.Attr(el.identifier or "", el.classes or {}, el.attributes or {})
  )
end

-- =========================
-- LINKS PARA OUTROS CAPÍTULOS
-- =========================
-- No HTML, o Quarto converte "4-lexico.qmd#sim-er-af" no endereço da página. Nos
-- outros formatos o livro é um documento só: o link vira "#sim-er-af", que o Pandoc
-- resolve (no EPUB, para o arquivo do capítulo; no PDF, pelo \label do bloco).
function Link(el)
  if FORMAT:match("html") or FORMAT:match("revealjs") then return nil end
  local frag = el.target:match("^[^/:#]+%.qmd#(.+)$")
  if frag then
    el.target = "#" .. frag
    return el
  end
  return nil
end

-- =========================
-- RETORNO DO FILTRO
-- =========================
return {
  { Meta = get_metadata },
  { Div = process_div },
  { CodeBlock = CodeBlock },
  { Link = Link }
}
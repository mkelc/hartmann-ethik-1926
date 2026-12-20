--[[
Pandoc Lua filter of the Hartmann edition, shared by the EPUB (html5) and the
PDF (latex) builds; build/build.py prepares the Markdown it runs on:

  * page markers arrive as empty spans  []{.pb p="123"}; a paragraph holding
    nothing else is a page break between blocks;
  * headings carry ids and a class (teil, abschnitt, kapitel, ua, vorwort,
    einleitung, einl) and their parts as spans (.nr, .titel, .zusatz);
  * *…* is always Sperrdruck, [ … ]{.antiqua} an Antiqua passage;
  * a paragraph "⁂" is an asterism, "{ed.: …}" an editorial note;
  * ::: {.titelblatt} and ::: {.druckvermerk} hold the 1926 title page.
]]

local is_latex = FORMAT:match('latex') ~= nil

local function raw(s)
  if is_latex then return pandoc.RawInline('latex', s) end
  return pandoc.RawInline('html', s)
end
local function rawblock(s)
  if is_latex then return pandoc.RawBlock('latex', s) end
  return pandoc.RawBlock('html', s)
end

local function write_inlines(inl)
  local fmt = is_latex and 'latex-smart' or 'html5'
  local s = pandoc.write(pandoc.Pandoc({pandoc.Plain(inl)}), fmt)
  return (s:gsub('%s+$', ''))
end

local function is_greek_cp(c)
  return (c >= 0x370 and c <= 0x3FF) or (c >= 0x1F00 and c <= 0x1FFF)
end
local function has_greek(s)
  for _, c in utf8.codes(s) do
    if is_greek_cp(c) then return true end
  end
  return false
end

local function html_escape(s)
  return (s:gsub('&', '&amp;'):gsub('<', '&lt;'):gsub('>', '&gt;'):gsub('"', '&quot;'))
end

-- page break markup -------------------------------------------------------
local function pb_inline(p)
  if is_latex then return raw('\\pb{' .. p .. '}') end
  return raw(string.format(
    '<span class="pb" epub:type="pagebreak" role="doc-pagebreak" id="s%s" aria-label="%s">[%s]</span>',
    p, p, p))
end
local function pb_block_html(p)
  return pandoc.RawBlock('html', string.format(
    '<div class="pbblock"><span class="pb" epub:type="pagebreak" role="doc-pagebreak" id="s%s" aria-label="%s">[%s]</span></div>',
    p, p, p))
end

local function pb_only(b)
  if (b.t == 'Para' or b.t == 'Plain') and #b.content == 1 then
    local s = b.content[1]
    if s.t == 'Span' and s.classes:includes('pb') then return s.attributes.p end
  end
  return nil
end

local function is_asterism(b)
  return b.t == 'Para' and #b.content == 1 and b.content[1].t == 'Str'
    and b.content[1].text == '⁂'
end

local function asterism()
  if is_latex then return rawblock('\\asterism') end
  return rawblock('<div class="asterism" role="separator" aria-label="Abschnittswechsel"><span>*\u{2003}*</span><br/><span>*</span></div>')
end

-- {ed.: …} paragraphs
local function ed_note(b)
  if b.t ~= 'Para' or #b.content == 0 then return nil end
  local first, last = b.content[1], b.content[#b.content]
  if first.t ~= 'Str' or first.text:sub(1, 5) ~= '{ed.:' then return nil end
  if last.t ~= 'Str' or last.text:sub(-1) ~= '}' then return nil end
  local inl = b.content:clone()
  local f = inl[1].text:sub(6)
  if f == '' then inl:remove(1); if inl[1] and inl[1].t == 'Space' then inl:remove(1) end
  else inl[1] = pandoc.Str(f) end
  local l = inl[#inl]
  inl[#inl] = pandoc.Str(l.text:sub(1, -2))
  return inl
end

-- {ed.: …} inside a paragraph (the three figure descriptions): [Ed.: …], small,
-- gray, marked as English
local function ed_span(body)
  while #body > 0 and (body[1].t == 'Space' or body[1].t == 'SoftBreak') do body:remove(1) end
  while #body > 0 and (body[#body].t == 'Space' or body[#body].t == 'SoftBreak') do body:remove() end
  if is_latex then
    local out = pandoc.List({raw('\\EdInline{')})
    out:extend(body)
    out:insert(raw('}'))
    return out
  end
  local inner = pandoc.List({pandoc.Str('['),
    pandoc.Span({pandoc.Str('Ed.:')}, pandoc.Attr('', {'ed-label'})), pandoc.Space()})
  inner:extend(body)
  inner:insert(pandoc.Str(']'))
  return pandoc.List({pandoc.Span(inner, pandoc.Attr('', {'ed'}, {lang = 'en'}))})
end

local function ed_inline(inl)
  local out, i, n, changed = pandoc.List(), 1, #inl, false
  while i <= n do
    local x = inl[i]
    local s = x.t == 'Str' and x.text:find('{ed.:', 1, true)
    if not s then
      out:insert(x); i = i + 1
    else
      local body, after, j, closed = pandoc.List(), '', i, false
      local function take(str)
        local e = str:find('}', 1, true)
        if e then
          if e > 1 then body:insert(pandoc.Str(str:sub(1, e - 1))) end
          after = str:sub(e + 1)
          return true
        end
        if str ~= '' then body:insert(pandoc.Str(str)) end
        return false
      end
      closed = take(x.text:sub(s + 5))
      while not closed and j < n do
        j = j + 1
        local y = inl[j]
        if y.t == 'Str' then closed = take(y.text) else body:insert(y) end
      end
      if not closed then
        out:insert(x); i = i + 1
      else
        if s > 1 then out:insert(pandoc.Str(x.text:sub(1, s - 1))) end
        out:extend(ed_span(body))
        if after ~= '' then out:insert(pandoc.Str(after)) end
        i, changed = j + 1, true
      end
    end
  end
  if changed then return out end
  return nil
end

-- the 1926 title page ----------------------------------------------------------
local function div_lines(div)
  local lines = {}
  for _, b in ipairs(div.content) do
    if b.t == 'Para' or b.t == 'Plain' then lines[#lines + 1] = b.content end
  end
  return lines
end

local function titelblatt(div, page)
  local L = div_lines(div)
  if is_latex then
    local args = ''
    for i = 1, 5 do args = args .. '{' .. write_inlines(L[i] or {}) .. '}' end
    return rawblock('\\TitelblattOriginal{' .. (page or '') .. '}' .. args)
  end
  local cls = {'tb-titel', 'tb-von', 'tb-autor', 'tb-jahr', 'tb-verlag'}
  local out = {'<div class="titelblatt-1926">'}
  for i = 1, #L do
    if i == 5 then out[#out + 1] = '<hr class="tb-linie"/>' end
    out[#out + 1] = string.format('<p class="%s">%s</p>', cls[i] or 'tb', write_inlines(L[i]))
  end
  out[#out + 1] = '</div>'
  return rawblock(table.concat(out, '\n'))
end

local function druckvermerk(div, page)
  local L = div_lines(div)
  if is_latex then
    return rawblock('\\Druckvermerk{' .. (page or '') .. '}{' .. write_inlines(L[1] or {}) .. '}')
  end
  return rawblock('<p class="druckvermerk">' .. write_inlines(L[1] or {}) .. '</p>')
end

-- block lists: page breaks between blocks, asterisms, notes, title page -------
local function process_blocks(blocks)
  local out = pandoc.List()
  local pending = nil -- LaTeX: page number waiting for the next paragraph
  for _, b in ipairs(blocks) do
    local p = pb_only(b)
    if p then
      if is_latex then pending = pending and (pending .. '}\\pbm{' .. p) or p
      else out:insert(pb_block_html(p)) end
    elseif is_asterism(b) then
      out:insert(asterism())
    elseif b.t == 'Div' and b.classes:includes('titelblatt') then
      out:insert(titelblatt(b, pending)); pending = nil
    elseif b.t == 'Div' and b.classes:includes('druckvermerk') then
      out:insert(druckvermerk(b, pending)); pending = nil
    else
      local ed = ed_note(b)
      if ed then
        if is_latex then
          local s = '\\EdNote{' .. write_inlines(ed) .. '}'
          if pending then s = '\\pbm{' .. pending .. '}' .. s; pending = nil end
          out:insert(rawblock(s))
        else
          out:insert(rawblock('<div class="ed" lang="en" xml:lang="en"><p><span class="ed-label">[Ed.:</span> '
            .. write_inlines(ed) .. '<span class="ed-label">]</span></p></div>'))
        end
      else
        if pending and is_latex then
          if b.t == 'Para' or b.t == 'Plain' then
            b.content:insert(1, pandoc.RawInline('latex', '\\pbm{' .. pending .. '}'))
            pending = nil
          elseif b.t ~= 'Header' then
            out:insert(pandoc.RawBlock('latex', '\\pbmblock{' .. pending .. '}'))
            pending = nil
          end
        end
        out:insert(b)
      end
    end
  end
  if pending then out:insert(pandoc.RawBlock('latex', '\\pbmblock{' .. pending .. '}')) end
  return out
end

-- headings -------------------------------------------------------------------
local function part(inlines, cls)
  for _, x in ipairs(inlines) do
    if x.t == 'Span' and x.classes:includes(cls) then return x.content end
  end
  return nil
end

local function strip_final_period(inl)
  inl = inl:clone()
  local last = inl[#inl]
  if last and last.t == 'Str' and last.text:sub(-1) == '.' then
    local t = last.text:sub(1, -2)
    if t == '' then inl:remove(#inl) else inl[#inl] = pandoc.Str(t) end
  end
  return inl
end

local function concat(...)
  local r = pandoc.List()
  for _, l in ipairs({...}) do
    if type(l) == 'string' then r:insert(pandoc.Str(l)) else r:extend(l) end
  end
  return r
end

local function Header_latex(h)
  local id = h.identifier
  local c = h.classes
  local nr, titel, zusatz = part(h.content, 'nr'), part(h.content, 'titel'), part(h.content, 'zusatz')
  local W = write_inlines
  if c:includes('teil') then
    return rawblock(string.format('\\Teil{%s}{%s}{%s}{%s}{%s}', id, W(nr), W(titel),
      W(zusatz or {}), W(concat(nr, '. ', titel, (zusatz and {pandoc.Space()} or {}), strip_final_period(zusatz or {})))))
  elseif c:includes('abschnitt') then
    return rawblock(string.format('\\Abschnitt{%s}{%s}{%s}{%s}', id, W(nr), W(titel),
      W(concat(nr, ': ', strip_final_period(titel)))))
  elseif c:includes('kapitel') then
    return rawblock(string.format('\\Kapitel{%s}{%s}{%s}{%s}{%s}', id, W(nr), W(titel),
      W(concat(nr, '. ', strip_final_period(titel))),
      W(concat((nr[1] and nr[1].t == 'Str') and nr[1].text or '', ' Kap. ', strip_final_period(titel)))))
  elseif c:includes('einl') then
    return rawblock(string.format('\\EinlAbschnitt{%s}{%s}{%s}{%s}', id, W(nr), W(titel),
      W(concat(nr, ' ', strip_final_period(titel)))))
  elseif c:includes('ua') then
    return rawblock(string.format('\\Unterabschnitt{%s}{%s}{%s}', id, W(h.content),
      W(strip_final_period(h.content))))
  elseif c:includes('vorwort') or c:includes('einleitung') then
    return rawblock(string.format('\\Hauptstueck{%s}{%s}{%s}', id, W(h.content),
      W(strip_final_period(h.content))))
  end
  return h
end

-- inline treatment -------------------------------------------------------------
-- LaTeX: \sperr must not swallow footnotes or page markers; split around them.
local function split_emph(e)
  local out, cur = pandoc.List(), pandoc.List()
  local function flush()
    if #cur > 0 then out:insert(raw('\\sperr{')); out:extend(cur); out:insert(raw('}')) end
    cur = pandoc.List()
  end
  for _, x in ipairs(e.content) do
    local is_pb = x.t == 'RawInline' and x.text:match('^\\pbm?{')
    if x.t == 'Note' or is_pb then flush(); out:insert(x) else cur:insert(x) end
  end
  flush()
  return out
end

local inline_filter = {
  Span = function(s)
    if s.classes:includes('pb') then return pb_inline(s.attributes.p) end
    if s.classes:includes('antiqua') then
      if is_latex then return concat({raw('\\antiqua{')}, s.content, {raw('}')}) end
      s.attributes['class'] = nil
      return pandoc.Span(s.content, pandoc.Attr('', {'antiqua'}))
    end
    return nil
  end,
  -- HTML only: one lang="grc" span per run of Greek words (LaTeX handles Greek by font).
  Inlines = function(inl)
    if is_latex then return nil end
    local function greek(x) return x and x.t == 'Str' and has_greek(x.text) end
    local out, i, n = pandoc.List(), 1, #inl
    while i <= n do
      if greek(inl[i]) then
        local run, j = pandoc.List({inl[i]}), i + 1
        while j <= n do
          if greek(inl[j]) then
            run:insert(inl[j]); j = j + 1
          elseif (inl[j].t == 'Space' or inl[j].t == 'SoftBreak') and greek(inl[j + 1]) then
            run:insert(inl[j]); j = j + 1
          else
            break
          end
        end
        out:insert(pandoc.Span(run, pandoc.Attr('', {}, {lang = 'grc'})))
        i = j
      else
        out:insert(inl[i]); i = i + 1
      end
    end
    return out
  end,
}

local emph_filter = {
  Emph = function(e)
    if is_latex then return split_emph(e) end
    return nil
  end,
}

-- brace schemata (pp. 498 and 513) -----------------------------------------
-- The print has two small tables with curly braces. The Markdown gives them as
-- an ordered list whose items close a group with "} label" (right braces) and
-- as a bullet list of group labels with nested numbered items (left braces).
local function trim(inl)
  local l = pandoc.List(inl)
  while #l > 0 and (l[1].t == 'Space' or l[1].t == 'SoftBreak') do l:remove(1) end
  while #l > 0 and (l[#l].t == 'Space' or l[#l].t == 'SoftBreak') do l:remove() end
  return l
end

local function item_inlines(item)
  if #item >= 1 and (item[1].t == 'Plain' or item[1].t == 'Para') then return item[1].content end
  return nil
end

local function split_brace(inl)
  for i, x in ipairs(inl) do
    if x.t == 'Str' and x.text == '}' then
      return trim({table.unpack(inl, 1, i - 1)}), trim({table.unpack(inl, i + 1)})
    end
  end
  return nil
end

local function numbered(n, inl)
  return n .. (is_latex and '.~' or '.\u{00A0}') .. write_inlines(inl)
end

local function list_start(l)
  return l.start or (l.listAttributes and l.listAttributes.start) or 1
end

local function schema_right(ol)
  local start, groups, cur, found = list_start(ol), {}, {}, false
  for k, it in ipairs(ol.content) do
    local inl = item_inlines(it)
    if not inl or #it > 1 then return nil end
    local before, label = split_brace(inl)
    table.insert(cur, numbered(start + k - 1, before or inl))
    if before then
      found = true
      table.insert(groups, {rows = cur, label = write_inlines(label)})
      cur = {}
    end
  end
  if not found then return nil end
  if #cur > 0 then table.insert(groups, {rows = cur}) end
  if is_latex then
    local out = {}
    for _, g in ipairs(groups) do
      if g.label then
        table.insert(out, '\\SchemaRechts{' .. table.concat(g.rows, '\\\\') .. '}{' .. g.label .. '}')
      else
        table.insert(out, '\\SchemaZeilen{' .. table.concat(g.rows, '\\\\') .. '}')
      end
    end
    return rawblock('\\begin{Schema}\n' .. table.concat(out, '\n') .. '\n\\end{Schema}')
  end
  local rows = {}
  for _, g in ipairs(groups) do
    for i, r in ipairs(g.rows) do
      local tr = '<tr><td class="s-item">' .. r .. '</td>'
      if i == 1 and g.label then
        tr = tr .. string.format('<td class="s-klammer-r" rowspan="%d">%s</td>', #g.rows, g.label)
      end
      table.insert(rows, tr .. '</tr>')
    end
  end
  return rawblock('<table class="schema" role="presentation">\n' .. table.concat(rows, '\n') .. '\n</table>')
end

local function schema_left(bl)
  local groups = {}
  for _, it in ipairs(bl.content) do
    local label = item_inlines(it)
    if not label or #it > 2 then return nil end
    local rows, nested = {}, it[2]
    if nested then
      if nested.t ~= 'OrderedList' then return nil end
      local start = list_start(nested)
      for k, sub in ipairs(nested.content) do
        local inl = item_inlines(sub)
        if not inl or #sub > 1 then return nil end
        table.insert(rows, numbered(start + k - 1, inl))
      end
    end
    table.insert(groups, {label = write_inlines(label), rows = rows})
  end
  if is_latex then
    local out = {}
    for _, g in ipairs(groups) do
      local cell
      if #g.rows > 1 then
        cell = '\\SchemaLinks{' .. table.concat(g.rows, '\\\\') .. '}'
      else
        cell = '\\SchemaOhne{' .. (g.rows[1] or '') .. '}'
      end
      table.insert(out, g.label .. ' & ' .. cell .. '\\\\')
    end
    return rawblock('\\begin{Schema}\n\\begin{tabular}{@{}r@{\\enspace}l@{}}\n'
      .. table.concat(out, '\n') .. '\n\\end{tabular}\n\\end{Schema}')
  end
  local rows = {}
  for _, g in ipairs(groups) do
    local n = math.max(#g.rows, 1)
    local span = n > 1 and (' rowspan="' .. n .. '"') or ''
    for i = 1, n do
      local tr = '<tr>'
      if i == 1 then
        tr = tr .. string.format('<td class="s-gruppe"%s>%s</td><td class="%s"%s></td>',
          span, g.label, n > 1 and 's-klammer-l' or 's-leer', span)
      end
      table.insert(rows, tr .. '<td class="s-item">' .. (g.rows[i] or '') .. '</td></tr>')
    end
  end
  return rawblock('<table class="schema" role="presentation">\n' .. table.concat(rows, '\n') .. '\n</table>')
end

function Pandoc(doc)
  doc = doc:walk({Blocks = process_blocks})
  doc = doc:walk({Inlines = ed_inline})
  doc = doc:walk(inline_filter)
  doc = doc:walk(emph_filter)
  doc = doc:walk({OrderedList = schema_right, BulletList = schema_left})
  if is_latex then
    doc = doc:walk({Header = Header_latex})
    doc = doc:walk({HorizontalRule = function() return rawblock('\\Schlussstrich') end})
  else
    doc = doc:walk({HorizontalRule = function() return rawblock('<hr class="schluss"/>') end})
  end
  return doc
end

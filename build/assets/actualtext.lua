--[[
Searchable letter-spacing for the PDF edition (loaded by build/assets/preamble.tex).

Sperrdruck is set with microtype's letter-spacing. PDF viewers rebuild words from
glyph positions, so a spaced word would be copied and searched as "W e r t" rather
than "Wert". Right before each page is shipped out, every letter-spaced word
fragment on a line is wrapped in a marked-content span carrying /ActualText with
its letters; viewers that honour ActualText (Acrobat, Poppler, pdf.js, PDFKit) then
copy and find the real word. A span never leaves its line, so it never crosses
a page or a text object.
]]

local GLYPH, KERN, DISC = node.id('glyph'), node.id('kern'), node.id('disc')
local HLIST, VLIST = node.id('hlist'), node.id('vlist')
local LITERAL_DIRECT = 2   -- \pdfextension literal direct: stays inside the text object

local function fontdata(fid)
  local hashes = fonts and fonts.hashes and fonts.hashes.identifiers
  return (hashes and hashes[fid]) or font.getfont(fid)
end

-- letter-spaced font instances carry the luaotfload feature kernfactor
local spaced = {}
local function is_spaced(fid)
  local v = spaced[fid]
  if v == nil then
    local f = fontdata(fid)
    local feat = f and f.specification and f.specification.features
      and f.specification.features.normal
    v = (feat and tonumber(feat.kernfactor) or 0) > 0
    spaced[fid] = v
  end
  return v
end

local function utf16hex_to_utf8(hex)
  local units = {}
  for h in hex:gmatch('%x%x%x%x') do units[#units + 1] = tonumber(h, 16) end
  local out, i = {}, 1
  while i <= #units do
    local u = units[i]
    if u >= 0xD800 and u <= 0xDBFF and units[i + 1] then
      out[#out + 1] = utf8.char(0x10000 + ((u - 0xD800) << 10) + (units[i + 1] - 0xDC00))
      i = i + 2
    else
      out[#out + 1] = utf8.char(u)
      i = i + 1
    end
  end
  return table.concat(out)
end

local texts = {}
local function glyph_text(n)
  local key = n.font .. ':' .. n.char
  local s = texts[key]
  if s then return s end
  local f = fontdata(n.font)
  local c = f and f.characters and f.characters[n.char]
  local u = c and c.unicode
  if type(u) == 'number' then
    s = utf8.char(u)
  elseif type(u) == 'table' then
    local t = {}
    for _, cp in ipairs(u) do t[#t + 1] = utf8.char(cp) end
    s = table.concat(t)
  elseif c and type(c.tounicode) == 'string' then
    s = utf16hex_to_utf8(c.tounicode)
  elseif n.char < 0xE000 or (n.char > 0xF8FF and n.char < 0xF0000) then
    s = utf8.char(n.char)
  else
    s = ''
  end
  texts[key] = s
  return s
end

local function utf16hex(s)
  local out = { 'FEFF' }
  for _, cp in utf8.codes(s) do
    if cp < 0x10000 then
      out[#out + 1] = string.format('%04X', cp)
    else
      cp = cp - 0x10000
      out[#out + 1] = string.format('%04X%04X', 0xD800 + (cp >> 10), 0xDC00 + (cp & 0x3FF))
    end
  end
  return table.concat(out)
end

local function literal(data)
  local n = node.new('whatsit', 'pdf_literal')
  n.mode = LITERAL_DIRECT
  n.data = data
  return n
end

local spans = 0

local function process(head)
  local n = head
  while n do
    local id = n.id
    if id == HLIST or id == VLIST then
      if n.list then n.list = process(n.list) end
      n = n.next
    elseif id == GLYPH and is_spaced(n.font) then
      local first, last = n, n
      local parts = { glyph_text(n) }
      local m = n.next
      while m do
        local mid = m.id
        if mid == GLYPH and is_spaced(m.font) then
          parts[#parts + 1] = glyph_text(m)
          last = m
        elseif mid == KERN then
          -- letter-spacing (microtype also turns kerning pairs into user kerns),
          -- font kerns and italic corrections stay inside the word
        elseif mid == DISC then
          for r in node.traverse_id(GLYPH, m.replace) do parts[#parts + 1] = glyph_text(r) end
        else
          break
        end
        m = m.next
      end
      local text = table.concat(parts)
      if text ~= '' then
        head = node.insert_before(head, first, literal('/Span<</ActualText<' .. utf16hex(text) .. '>>>BDC'))
        head = node.insert_after(head, last, literal('EMC'))
        spans = spans + 1
      end
      n = m
    else
      n = n.next
    end
  end
  return head
end

luatexbase.add_to_callback('pre_shipout_filter', function(head)
  return process(head)
end, 'hartmann.actualtext')

luatexbase.add_to_callback('finish_pdffile', function()
  texio.write_nl('log', string.format('ActualText spans for letter-spaced text: %d', spans))
end, 'hartmann.actualtext.report')

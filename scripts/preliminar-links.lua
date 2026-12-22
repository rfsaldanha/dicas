-- As remissões editoriais continuam legíveis na edição parcial, sem links
-- para páginas que não fazem parte dela.
local directory = PANDOC_SCRIPT_FILE:match('^(.*[/\\])') or './'
local metadata = dofile(directory .. 'chapter_metadata.lua')
local present = {}
for _, path in ipairs(metadata.paths('_quarto-preliminar.yml')) do present[path] = true end
local omitted_sections = {}
for id, chapter in pairs(metadata.chapters()) do
  if not present[chapter.path] then
    omitted_sections[id] = 'capítulo ' .. chapter.number
  end
end

function Cite(cite)
  local has_omitted = false
  for _, citation in ipairs(cite.citations) do
    has_omitted = has_omitted or omitted_sections[citation.id] ~= nil
  end
  if not has_omitted then return end

  local result = pandoc.Inlines({})
  local retained = {}
  local function separate()
    if #result > 0 then result:insert(pandoc.Space()) end
  end
  local function flush()
    if #retained > 0 then
      separate()
      result:insert(pandoc.Cite({}, retained))
      retained = {}
    end
  end
  for _, citation in ipairs(cite.citations) do
    local label = omitted_sections[citation.id]
    if label then
      flush()
      separate()
      result:extend(citation.prefix)
      result:insert(pandoc.Str(label))
      result:extend(citation.suffix)
    else
      retained[#retained + 1] = citation
    end
  end
  flush()
  return result
end

function Link(link)
  local target = link.target:gsub("[?#].*$", "")
  if target:match("^%a[%w+.-]*:") or target:match("^//") then
    return
  end
  if target:match("backmatter/apendice%-[^/]+%.[%w]+$") then
    local label = link.content
    label:insert(pandoc.Space())
    label:extend(pandoc.Inlines("da edição completa"))
    return label
  end
  if target:match("chapters/part%-[34]/")
      or target:match("chapters/part%-1/06%-indicador%-decisao%.html$")
      or target:match("frontmatter/agradecimentos%.[%w]+$")
      or target:match("frontmatter/prefacio%.[%w]+$")
      or target:match("backmatter/glossario%.[%w]+$")
      or target:match("backmatter/indice%-fontes%.[%w]+$")
      or target:match("backmatter/indice%-instituicoes%.[%w]+$")
      or target:match("backmatter/indice%-indicadores%.[%w]+$")
      or target:match("backmatter/lista%-fichas%.[%w]+$") then
    return link.content
  end
end

from pathlib import Path
import json
from playwright.sync_api import sync_playwright
ROOT=Path('/mnt/data/drive2/dicas');proof=ROOT/'_output/proofs/revisao-parte-iii';proof.mkdir(parents=True,exist_ok=True)
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome')
 for ch in range(12,17):
  path=next((ROOT/'chapters/part-3').glob(f'{ch:02d}-*.qmd'))
  for theme,width in [('light',1280),('dark',1280),('light',390),('dark',390)]:
   page=browser.new_page(viewport={'width':width,'height':1000},device_scale_factor=1,color_scheme=theme)
   page.goto('http://127.0.0.1:8765/'+str(path.relative_to(ROOT).with_suffix('.html')),wait_until='networkidle')
   # The page's own toggle updates the complete Quarto theme, including navbar.
   is_dark=page.locator('body').evaluate("e=>e.classList.contains('quarto-dark')")
   if (theme=='dark')!=is_dark:
    page.evaluate('window.quartoToggleColorScheme()');page.wait_for_timeout(150)
   result=page.evaluate('''() => ({width:innerWidth,documentWidth:document.documentElement.scrollWidth,
      missing:[...document.querySelectorAll('main img')].filter(i=>!i.complete||i.naturalWidth===0).map(i=>i.src),
      figures:document.querySelectorAll('main div[id^="fig-"]').length, actualTheme:document.body.classList.contains('quarto-dark')?'dark':'light',
      opening:!!document.querySelector('img.chapter-opening-image, .chapter-opening img, .chapter-opening-image img')})''')
   result.update(chapter=ch,theme=theme);results.append(result)
   assert result['documentWidth']==width and not result['missing'] and result['opening'],result
   assert result['actualTheme']==theme and result['figures']=={12:10,13:12,14:13,15:15,16:10}[ch],result
   page.screenshot(path=str(proof/f'cap{ch}-{width}-{theme}.jpg'),type='jpeg',quality=85)
   if theme=='light' and width==1280:
    figure=page.locator('main figure').first
    figure.screenshot(path=str(proof/f'cap{ch}-primeira-figura.jpg'),type='jpeg',quality=90)
   page.close()
 browser.close()
(proof/'web-verificacao.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))

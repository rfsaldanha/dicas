from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path('/mnt/data/drive2/dicas');records=json.loads((root/'assets/artwork-catalog.json').read_text())['figures']
issues=[]
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome');page=browser.new_page()
 for r in records:
  if r['chapter']<12:continue
  svg=(root/'assets/figures'/r['svg']).read_text()
  page.set_content('<html><body>'+svg+'</body></html>')
  result=page.evaluate('''async () => {
    await Promise.all([...document.fonts].map(f => f.load())); await document.fonts.ready;
    const svg=document.querySelector('svg'),v=svg.viewBox.baseVal;
    const boxes=[...svg.querySelectorAll('text')].map(n=>{const b=n.getBBox();return {text:n.textContent,x:b.x,y:b.y,w:b.width,h:b.height};});
    const outside=boxes.filter(b=>b.x < -1 || b.y < -1 || b.x+b.w > v.width+1 || b.y+b.h > v.height+1);
    const overlaps=[];
    for(let i=0;i<boxes.length;i++)for(let j=i+1;j<boxes.length;j++){
      const a=boxes[i],b=boxes[j];
      if(Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x)>4 && Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)>4)overlaps.push([a.text,b.text]);
    }
    const embedded=[...document.fonts].map(f=>f.family.replaceAll(String.fromCharCode(34),'').replaceAll(String.fromCharCode(39),''));
    const substituted=[...svg.querySelectorAll('text')].filter(n=>!embedded.some(f=>getComputedStyle(n).fontFamily.includes(f))).map(n=>n.textContent);
    return {outside,overlaps,substituted};
  }''')
  if result['outside'] or result['overlaps'] or result['substituted']:issues.append({'svg':r['svg'],**result})
 browser.close()
Path('/tmp/dicas-svg-layout.json').write_text(json.dumps(issues,ensure_ascii=False,indent=2))
print(json.dumps(issues,ensure_ascii=False,indent=2))

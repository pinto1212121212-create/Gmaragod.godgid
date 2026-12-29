# 🖼️ בונה את ההסברים המאוירים: python3 .claude/tools/explain/build.py [שם ...]
# spec.py: E['שם'] = page(...) (רכיבים ב־exlib.py). raw/*.html: איורים שנכתבו ביד (רבה, רב יוסף).
# פלט: explain/<שם>.jpg (רוחב 1200). אחר כך מוסיפים את השם ל־explain-data.js (EXPLAIN + EXPLAIN_TITLE).
import os, sys, glob, subprocess, json
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
sys.path.insert(0, H)
from spec import E
OUT = os.path.join(ROOT, '.claude', 'out', 'explain'); os.makedirs(OUT, exist_ok=True)
pages = dict(E)
from exlib import upgrade_raw
for f in glob.glob(os.path.join(H, 'raw', '*.html')): pages[os.path.basename(f)[:-5]] = upgrade_raw(open(f, encoding='utf-8').read())
names = sys.argv[1:] or list(pages)
import re
# 🔠 אותיות גדולות יותר (המשתמש: ״זה קטן״): כל font-size בפיקסלים ×1.3, רוחב הדף נשאר 900
FS = 1.3
big = lambda h: re.sub(r'font-size:\s*(\d+(?:\.\d+)?)px', lambda m: f'font-size:{round(float(m.group(1)) * FS)}px', h)
for n in names: open(os.path.join(OUT, n + '.html'), 'w', encoding='utf-8').write(big(pages[n]))
js = """const { chromium } = require('playwright'); const [D, ...names] = process.argv.slice(2);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 900, height: 1000 }, deviceScaleFactor: 2 });
  for (const n of names) { await p.goto('file://' + D + '/' + n + '.html'); await p.waitForTimeout(300); await p.screenshot({ path: D + '/' + n + '.png', fullPage: true }); }
  await b.close(); })();"""
open(os.path.join(OUT, 'shot.js'), 'w').write(js)
subprocess.run(['node', os.path.join(OUT, 'shot.js'), OUT, *names], check=True, cwd=ROOT)
for n in names:
    im = Image.open(os.path.join(OUT, n + '.png')).convert('RGB'); im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
    im.save(os.path.join(ROOT, 'explain', n + '.jpg'), quality=84, optimize=True); print('explain/' + n + '.jpg', im.size)
# 🔄 גרסה לכל איור (EXV ב־explain.js): איור שנבנה מחדש מקבל כתובת חדשה, ולכן הטלפון לא מציג את העותק השמור הישן
import hashlib, json as _j
ev = {os.path.basename(f)[:-4]: hashlib.md5(open(f, 'rb').read()).hexdigest()[:8] for f in sorted(glob.glob(os.path.join(ROOT, 'explain', '*.jpg')))}
xp = os.path.join(ROOT, 'explain.js'); xs = open(xp, encoding='utf-8').read()
line = 'const EXV = ' + _j.dumps(ev, separators=(',', ':')) + ';'
xs = re.sub(r'^const EXV = .*;$', lambda m: line, xs, flags=re.M) if re.search(r'^const EXV = ', xs, re.M) else xs.replace('\nfunction explainCardN', '\n' + line + '\nconst exSrc = n => `explain/${n}.jpg` + (EXV[n] ? `?i=${EXV[n]}` : \'\');\nfunction explainCardN', 1)
open(xp, 'w', encoding='utf-8').write(xs)

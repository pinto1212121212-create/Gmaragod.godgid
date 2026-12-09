"""בדיקה בעין של כל הסימונים בדף: לכל קטע תמונה אחת, וכל שלב צבוע בצבע אחר עם המספר שלו בתחילתו.
שימוש: python3 .claude/tools/megillah/audit2.py 3a [קטעים...]  → .claude/out/a2-<ref>-<i>.png"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
ref = sys.argv[1]; only = sys.argv[2:]
page = open(os.path.join(ROOT, '.claude/src/megillah/page.src.html'), encoding='utf-8').read()
DL = json.loads(re.search(r'const DAF_LINES = (\{.*?\});\n', page, re.S).group(1))
SP = json.loads(re.search(r'const BEAT_SPAN = (\{.*?\});\n', page, re.S).group(1))
COL = [(255, 80, 80, 110), (60, 200, 90, 110), (70, 130, 255, 110), (255, 190, 0, 120), (200, 90, 255, 110), (0, 200, 220, 110)]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
def slots(lines):
    out = []
    for li, ln in enumerate(lines):
        y0, y1, xl, xr, t0, t1, gaps = ln
        bs = [xr] + sorted([g for g in gaps if xl + 0.01 < g < xr - 0.01], reverse=True) + [xl]
        for wi in range(len(bs) - 1): out.append((li, bs[wi], bs[wi + 1]))
    return out
for i in sorted({k.split('-')[1] for k in DL if k.startswith(ref + '-')}, key=int):
    if only and i not in only: continue
    im0 = Image.open(os.path.join(ROOT, f'megillah-img/{ref}-{i}.jpg')).convert('RGB'); W, H = im0.size
    im = im0
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); L = DL[f'{ref}-{i}']; sl = slots(L)
    for bi, (a, b) in sorted(SP.get(ref, {}).get(i, {}).items(), key=lambda x: int(x[0])):
        c = COL[int(bi) % len(COL)]
        for k in range(a, min(b, len(sl) - 1) + 1):
            li, xa, xb = sl[k]; d.rectangle([xb * W, L[li][4] * H, xa * W, L[li][5] * H], fill=c)
        li, xa, xb = sl[min(a, len(sl) - 1)]
        x = xa * W; y = L[li][4] * H
        d.line([x, y - 6, x, L[li][5] * H + 4], fill=(0, 0, 0, 255), width=4)   # קו בתחילת השלב
        d.rectangle([x - 2, y - 26, x + 26, y - 4], fill=(0, 0, 0, 255)); d.text((x + 1, y - 27), str(bi), fill=(255, 255, 0, 255), font=F)
    out = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    out.thumbnail((1100, 5000)); fn = os.path.join(ROOT, f'.claude/out/a2-{ref}-{i}.png'); out.save(fn); print(fn)

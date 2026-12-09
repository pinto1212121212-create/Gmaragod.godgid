"""מחשב BEAT_SPAN לדף מתוך <ref>_lines.py (שורות הדף עם ‖) ו־DAF_LINES שזוהו בחיתוכים.
כל שורה בחיתוך מותאמת לשורה בדף לפי הגובה; בשורה שמספר המילים שזוהו שונה מהטקסט — מיפוי יחסי.
שימוש: python3 .claude/tools/megillah/spans.py 2b   (ואז audit לבדיקה בעין)"""
import json, os, re, sys, importlib.util
import numpy as np
from PIL import Image
ref = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sp = importlib.util.spec_from_file_location('l', os.path.join(HERE, ref + '_lines.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
LINES = m.LINES
page = open(os.path.join(ROOT, '.claude/src/megillah/page.src.html'), encoding='utf-8').read()
DL = json.loads(re.search(r'const DAF_LINES = (\{.*?\});\n', page, re.S).group(1))
R = json.load(open(os.path.join(ROOT, '.claude/data/megillah/ranges.json')))[ref]
P = json.load(open(os.path.join(ROOT, '.claude/data/megillah/pages.json')))[ref]
# מרכזי השורות בדף (פרופיל דיו בטור)
a = np.asarray(Image.open(os.path.join(ROOT, f'megillah-img/{ref}-full.jpg')).convert('L')).astype(float)
thr, nb, wb = P[1], P[2], P[3]
def centers(x0, x1, y0, y1):
    p = (a[y0:y1, x0:x1] < 120).mean(1); out = []; s = None
    for i, v in enumerate(p):
        if v > .02 and s is None: s = i
        elif v <= .02 and s is not None:
            if i - s > 4: out.append(y0 + (s + i) / 2)
            s = None
    return out
C = list(m.CENTERS) if hasattr(m, 'CENTERS') else centers(nb[0] + 10, nb[1] - 10, 140, thr) + centers(wb[0] + 5, wb[1] - 5, thr, a.shape[0] - 60)
C = C[:len(LINES)]
while len(C) < len(LINES): C.append(C[-1] + (C[-1] - C[-2]))   # שורה אחרונה קצרה (״בנס״)
assert len(C) == len(LINES), (len(C), len(LINES))
# מילים ושלבים בכל שורה
words = []   # (line, k_in_line, beat)
b = 0
for li, ln in enumerate(LINES):
    k = 0
    for tok in ln.split():
        if tok == '‖': b += 1; continue
        words.append((li, k, b)); k += 1
nexp = [sum(1 for w in words if w[0] == li) for li in range(len(LINES))]
keys = []
sys.path.insert(0, HERE); D = __import__(ref)
for si, sc in enumerate(D.S):
    for bi in range(len(sc['beats'])): keys.append((si, bi))
assert len(keys) == b + 1
# שורה שבה מספר המילים שזוהו שונה מהטקסט: מחשבים מחדש את הרווחים — ne-1 הרווחים הרחבים ביותר בשורה
def refit(i, ln, ne, toks=None):
    """בוחר ne-1 רווחים מתוך כל הרווחים בשורה: רחב — טוב, וקרוב למקום הצפוי לפי מספר האותיות של כל מילה — טוב."""
    im = np.asarray(Image.open(os.path.join(ROOT, f'megillah-img/{ref}-{i}.jpg')).convert('L')).astype(float); H, W = im.shape
    y0p, y1p = int(ln[4] * H), max(int(ln[5] * H), int(ln[4] * H) + 2); x0p, x1p = int(ln[2] * W), int(ln[3] * W)
    band = im[y0p + int((y1p - y0p) * .15):y1p - int((y1p - y0p) * .1), x0p:x1p]
    ink = (band < np.median(im) - 60).sum(axis=0); runs = []; st = None
    for x, v in enumerate(ink):
        if v <= 1:
            if st is None: st = x
        else:
            if st is not None and x - st >= 2: runs.append((x - st, (st + x) / 2))
            st = None
    if len(runs) < ne - 1 or ne < 2: return None
    span = x1p - x0p
    if toks:   # המקום הצפוי של כל גבול (מימין לשמאל), לפי מספר האותיות
        ln_ = [max(1.0, len(re.sub(r'[׳״"\'\[\]()]', '', t)) + .6) for t in toks]; tot = sum(ln_); acc = 0; exp = []
        for L_ in ln_[:-1]: acc += L_; exp.append(span * (1 - acc / tot))
    else: exp = None
    runs.sort(key=lambda r: -r[1])   # מימין לשמאל
    wmax = max(r[0] for r in runs)
    n, k = len(runs), ne - 1; NEG = -1e9
    best = [[NEG] * (k + 1) for _ in range(n + 1)]; back = {}
    for a in range(n + 1): best[a][0] = 0
    for j in range(1, k + 1):
        for a in range(j, n + 1):
            w, c = runs[a - 1]
            sc = w / wmax - (abs(c - exp[j - 1]) / span * 4 if exp else 0)
            cand = max(range(j - 1, a), key=lambda b: best[b][j - 1]) if j > 1 else None
            prev = best[cand][j - 1] if cand is not None else 0
            if j > 1 and prev <= NEG / 2: continue
            best[a][j] = prev + sc; back[(a, j)] = cand
    a = max(range(k, n + 1), key=lambda a: best[a][k]); pick = []
    for j in range(k, 0, -1):
        pick.append(runs[a - 1]); a = back.get((a, j))
        if a is None and j > 1: return None
    return sorted(round((x0p + c) / W, 4) for _, c in pick)
def inkx(i, ln):
    im = np.asarray(Image.open(os.path.join(ROOT, f'megillah-img/{ref}-{i}.jpg')).convert('L')).astype(float); H, W = im.shape
    y0p, y1p = int(ln[4] * H), max(int(ln[5] * H), int(ln[4] * H) + 2)
    col = (im[y0p:y1p] < np.median(im) - 60).sum(axis=0); idx = np.where(col > 1)[0]
    return (round(idx[0] / W, 4), round((idx[-1] + 1) / W, 4)) if len(idx) else None
changed = 0
for i in sorted(R, key=int):
    y0, y1 = R[i]; seen = {}
    for ln in DL[f'{ref}-{i}']:
        cy = y0 + (ln[4] + ln[5]) / 2 * (y1 - y0); g = int(np.argmin([abs(c - cy) for c in C]))
        if abs(C[g] - cy) > 9: continue   # לא שורת גמרא (רש״י/תוספות מתחת לגמרא)
        seen.setdefault(g, []).append(ln)
    for g, lns in seen.items():
        if len(lns) != 1: continue   # שורה שמתחלקת לכמה (המסגרת) — לא נוגעים
        ln = lns[0]; ne = sum(1 for w in words if w[0] == g)
        ex = inkx(i, ln)   # רוחב הדיו האמיתי: רווח רחב בשורה מיושרת נראה לפעמים כמו שוליים, וחותך מילים משמאל
        if ex and (ln[2] - ex[0] > .03 or ex[1] - ln[3] > .03): ln[2], ln[3] = ex; changed += 1
        nd = len([x for x in ln[6] if ln[2] + .01 < x < ln[3] - .01]) + 1
        if ne > 1:   # כל שורה: מתאימים את הרווחים למילים הצפויות
            gg = refit(i, ln, ne, [t for t in LINES[g].split() if t != '‖'])
            if gg: ln[6] = gg; changed += 1
if changed:
    page = re.sub(r'const DAF_LINES = \{.*?\};\n', lambda mm: 'const DAF_LINES = ' + json.dumps(DL) + ';\n', page, count=1, flags=re.S)
    open(os.path.join(ROOT, '.claude/src/megillah/page.src.html'), 'w', encoding='utf-8').write(page)
    print('תוקנו רווחים ב־', changed, 'שורות')
SP = {}
for i in sorted(R, key=int):
    y0, y1 = R[i]; lines = DL[f'{ref}-{i}']
    slot0 = 0; gl = []
    for ln in lines:
        nd = len([g for g in ln[6] if ln[2] + .01 < g < ln[3] - .01]) + 1
        cy = y0 + (ln[4] + ln[5]) / 2 * (y1 - y0)
        g = int(np.argmin([abs(c - cy) for c in C]))
        if abs(C[g] - cy) <= 9: gl.append((g, slot0, nd))
        slot0 += nd
    span = {}
    for (si, bi) in keys:
        if str(si) != i and not any(True for _ in []): pass
    for bidx, (si, bi) in enumerate(keys):
        ws = [w for w in words if w[2] == bidx]
        hits = []
        for (g, s0, nd) in gl:
            for (li, k, _) in ws:
                if li == g:
                    ne = nexp[g]   # מילה k מתוך ne בשורה ← תיבות [lo, hi] מתוך nd שזוהו
                    lo = s0 + min(nd - 1, int(k * nd / ne)); hi = s0 + max(lo - s0, min(nd - 1, -(-(k + 1) * nd // ne) - 1))
                    hits += [lo, hi]
        if hits and si == int(i): span[str(bi)] = [min(hits), max(hits)]
        elif hits and si != int(i): pass
    prev = -1
    for bi in sorted(span, key=int):   # בלי חפיפה בין שלבים סמוכים
        a0, a1 = span[bi]
        if a0 <= prev: a0 = prev + 1
        span[bi] = [a0, max(a0, a1)]; prev = span[bi][1]
    SP[i] = span
print(json.dumps(SP))
upd = {f'{ref}:{i}:{bi}': v for i, d in SP.items() for bi, v in d.items()}
json.dump(upd, open(os.path.join(ROOT, '.claude/out/spans.json'), 'w'))
missing = [f'{si}:{bi}' for si, bi in keys if str(bi) not in SP.get(str(si), {})]
print('חסר:', missing or 'אין')

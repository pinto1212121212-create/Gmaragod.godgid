#!/usr/bin/env python3
"""בונה את האתר מהמקור: .claude/src/taanit.src.html  →  taanit.html (קוד) + taanit-data/<ref>.js (תוכן לכל דף).

למה: taanit.html עבר 1MB, והטלפון הוריד את כל הדפים בכל פתיחה. עכשיו נטען רק הדף שנכנסים אליו
(והשכנים שלו ברקע). המקור נשאר קובץ אחד — כל הכלים (daf_tool, split_beat) עובדים עליו כמו קודם.

  python3 .claude/tools/build.py        ← אחרי כל שינוי במקור (daf_tool מריץ את זה לבד)

**לא עורכים את taanit.html או את taanit-data/ ביד** — הם נדרסים בכל build.
מה עובר לקובץ של כל דף: amudim[ref].translation/rashi/tosafot/scenes, השורות של הדף ב־WBW/PUNCT/TAKHLES,
DAF_LINES ו־CONTEXT (מ־context-data.js) של הדף, וההגדרות של ״זה מול זה״ (pair) של הקטעים שלו. כל השאר (קוד, MISHNA/PAIRS, BEAT_SPAN,
BEAT_LOC, DAF_SRC, WDICT, KEY_TERMS) נשאר ב־taanit.html.
"""
import hashlib, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
# 📚 מסכת: GM_MAS (ברירת מחדל taanit). מסכת אחרת (למשל megillah) = הקוד של תענית + הנתונים מ־.claude/src/<מסכת>/
# (page.src.html, tree-data.js, context-data.js, people-data.js, rashi-data.js, psuk-data.js, explain-data.js).
# כך כל שינוי בקוד חל על כל המסכתות: build של תענית בונה בסוף גם את שאר המסכתות.
MAS = os.environ.get('GM_MAS', 'taanit')
MAS_CFG = {'taanit': {'name': 'תענית', 'last': (31, 'a')}, 'megillah': {'name': 'מגילה', 'last': (32, 'a')}}
TSRC = os.path.join(ROOT, '.claude', 'src', 'taanit.src.html')
if MAS == 'taanit':
    SRC = TSRC
else:
    SRC = os.path.join(ROOT, '.claude', 'out', MAS + '.merged.src.html')
OUT = os.path.join(ROOT, MAS + '.html')
DDIR = os.path.join(ROOT, MAS + '-data')


def scan_expr_end(s, i):
    """i = תחילת ביטוי JS (אחרי '= '). מחזיר את האינדקס אחרי ה־';' שסוגר אותו (מתחשב במחרוזות, תבניות ${} והערות)."""
    depth, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in '\'"`':
            i = scan_expr_end_str(s, i); continue
        if s.startswith('//', i):
            i = s.index('\n', i); continue
        if s.startswith('/*', i):
            i = s.index('*/', i) + 2; continue
        if c in '([{': depth += 1
        elif c in ')]}': depth -= 1
        elif c == ';' and depth == 0:
            return i + 1
        i += 1
    raise SystemExit('לא נמצא סוף לביטוי')


def scan_expr_end_str(s, i):
    """i על ' " או ` — מחזיר את האינדקס אחרי סוף המחרוזת"""
    q = s[i]
    if q != '`':
        i += 1
        while s[i] != q:
            i += 2 if s[i] == '\\' else 1
        return i + 1
    i += 1
    while True:
        if s[i] == '\\': i += 2; continue
        if s[i] == '`': return i + 1
        if s.startswith('${', i):
            d = 1; i += 2
            while d:
                if s[i] in '\'"`': i = scan_expr_end_str(s, i); continue
                if s[i] in '([{': d += 1
                elif s[i] in ')]}': d -= 1
                i += 1
            continue
        i += 1


def obj_block(s, name):
    a = f'const {name} = {{\n'
    i = s.index(a) + len(a); j = s.index('\n};', i)
    return i, j


def merge():
    """מסכת שאינה תענית: לוקחים את taanit.src.html, מוציאים ממנו את כל הנתונים של תענית, ומכניסים את הנתונים של המסכת."""
    s = open(TSRC, encoding='utf-8').read()
    D = open(os.path.join(ROOT, '.claude', 'src', MAS, 'page.src.html'), encoding='utf-8').read()
    name, (last_d, last_a) = MAS_CFG[MAS]['name'], MAS_CFG[MAS]['last']
    # 1. הקטעים של תענית (amudim[ref].X = ...)
    pos = None; rx = re.compile(r"amudim\['\w+'\]\.(?:translation|rashi|tosafot|scenes) = ")
    while True:   # אחד אחד מההתחלה (כמו בהמשך build) — יש ביטויים שהסורק מאחד
        m = rx.search(s)
        if not m: break
        j = scan_expr_end(s, m.end()); s = s[:m.start()] + s[j:].lstrip('\n'); pos = m.start() if pos is None else pos
    s = re.sub(r"for \(const \[i, cfg\] of \[\[.*?\]\]\) Object\.assign\(amudim\['(\w+)'\]\.scenes\[i\], cfg\);\n", '', s, flags=re.S)
    for nm in ['MISHNA', 'PAIRS']:
        a = f'Object.assign({nm}, {{'
        while a in s:
            i = s.index(a); j = scan_expr_end(s, i + len('Object.assign')); s = s[:i] + s[j:].lstrip('\n')
    # 2. הקבועים: מהמסכת (או ריק)
    def expr(src, nm):
        a = f'const {nm} = '; i = src.index(a) + len(a); return i, scan_expr_end(src, i)
    for nm in ['perakim', 'AMUD_NAME', 'PAGE_BOX', 'MG_START', 'WBW', 'PUNCT', 'TAKHLES', 'DAF_LINES', 'BEAT_SPAN', 'BEAT_LOC', 'DAF_SRC', 'MISHNA', 'PAIRS', 'ED_LINES', 'ED_GEO']:
        i, j = expr(s, nm)
        if f'const {nm} = ' in D: a, b = expr(D, nm); val = D[a:b]
        else: val = ('new Set();' if nm == 'MG_START' else '{};')
        s = s[:i] + val + s[j:]
    # 3. ״זה מול זה״: השורות של המסכת
    a = "for (const [ref, i, cfg] of [\n"; i = s.index(a) + len(a); j = s.index("]) Object.assign(amudim[ref].scenes[i], cfg);", i)
    rows = ''
    if a in D: i2 = D.index(a) + len(a); rows = D[i2:D.index("]) Object.assign(amudim[ref].scenes[i], cfg);", i2)]
    s = s[:i] + rows + s[j:]
    # 4. הקטעים של המסכת — במקום של הקטעים של תענית
    blocks = []
    for m in re.finditer(r"amudim\['\w+'\]\.(?:translation|rashi|tosafot|scenes) = ", D):
        blocks.append(D[m.start():scan_expr_end(D, m.end())])
    s = s[:pos] + '\n\n'.join(blocks) + '\n\n' + s[pos:]
    # 5. רשימת הדפים, שמות ועיצוב
    old = "for (let d = 2; d <= 31; d++) {\n  for (const a of ['a', 'b']) {\n    if (d === 31 && a === 'b') continue;"
    assert old in s, 'stubs'
    s = s.replace(old, f"for (let d = 2; d <= {last_d}; d++) {{\n  for (const a of ['a', 'b']) {{\n    if (d === {last_d} && a === 'b'{' && false' if last_a == 'b' else ''}) continue;")
    for a, b in [('<title>תענית — אנימציה לכל המסכת</title>', f'<title>{name} — לימוד הגמרא</title>'),
                 ("content: 'תענית · '", f"content: '{name} · '"), ('<small>מסכת</small>תענית', f'<small>מסכת</small>{name}'),
                 ("'<b>תענית</b> · '", f"'<b>{name}</b> · '"), ('// PEREK DATA — מסכת תענית', f'// PEREK DATA — מסכת {name}'),
                 ('taanit-data/', MAS + '-data/'), ("'gemara:taanit'", f"'gemara:{MAS}'"), ("localStorage.setItem('gemara:last', 'taanit')", f"localStorage.setItem('gemara:last', '{MAS}')"),
                 ("'gemara:hist'", f"'gemara:{MAS}:hist'"), ("'gemara:read'", f"'gemara:{MAS}:read'"), ("'gemara:stars'", f"'gemara:{MAS}:stars'"),
                 ('tree.html', f'tree-{MAS}.html'), ('\\/tree\\.html', f'\\/tree-{MAS}\\.html')]:
        assert a in s, a; s = s.replace(a, b)
    first = re.search(r"amudim\['(\w+)'\]", '\n'.join(blocks)).group(1)   # הדף הראשון שנבנה — ברירת המחדל בכניסה
    a = "  ref: '4b',\n  sceneIdx"; assert a in s, 'state.ref'; s = s.replace(a, f"  ref: '{first}',\n  sceneIdx")
    os.makedirs(os.path.dirname(SRC), exist_ok=True)
    open(SRC, 'w', encoding='utf-8').write(s)


def tree_page():
    """tree-<מסכת>.html = העץ של תענית, עם המפה והקישורים של המסכת"""
    t = open(os.path.join(ROOT, 'tree.html'), encoding='utf-8').read()
    for a, b in [('data/taanit/', f'data/{MAS}/'), ('taanit.html', f'{MAS}.html')]:
        assert a in t, a; t = t.replace(a, b)
    t = t.replace('תענית', MAS_CFG[MAS]['name'])
    open(os.path.join(ROOT, f'tree-{MAS}.html'), 'w', encoding='utf-8').write(t)


def main():
    import subprocess
    env = dict(os.environ)
    if MAS != 'taanit':
        merge(); env.update(GM_MAS=MAS, GM_MAS_NAME=MAS_CFG[MAS]['name'], GM_SRC_HTML=SRC, GM_SRC_DIR=os.path.join(ROOT, '.claude', 'src', MAS), GM_NO_COMMON='1')
    subprocess.run(['node', os.path.join(ROOT, '.claude', 'tools', 'build-pack.js')], check=True, env=env)
    s = open(SRC, encoding='utf-8').read()
    bi = s.index('const BEAT_LOC = ') + len('const BEAT_LOC = ')
    refs = list(json.loads(s[bi:s.index(';\n', bi)]).keys())
    parts = {r: [] for r in refs}

    # 1. amudim['ref'].X = ...;
    for r in refs:
        for fld in ['translation', 'rashi', 'tosafot', 'scenes']:
            a = f"amudim['{r}'].{fld} = "
            while a in s:
                i = s.index(a); j = scan_expr_end(s, i + len(a))
                parts[r].append(s[i:j])
                s = s[:i] + s[j:].lstrip('\n') if s[j:j + 1] == '\n' else s[:i] + s[j:]

    # 2. הגדרות ״זה מול זה״ מיוחדות ל־4b, והלולאה הכללית
    m = re.search(r"for \(const \[i, cfg\] of \[\[.*?\]\]\) Object\.assign\(amudim\['(\w+)'\]\.scenes\[i\], cfg\);\n", s, re.S)
    if m:
        parts[m.group(1)].append(m.group(0).rstrip('\n')); s = s[:m.start()] + s[m.end():]
    a = "for (const [ref, i, cfg] of [\n"; i = s.index(a) + len(a); j = s.index("]) Object.assign(amudim[ref].scenes[i], cfg);", i)
    keep, per = [], {}
    for ln in s[i:j].split('\n'):
        mm = re.match(r"^\s*\['(\w+)', (\d+), (\{.*\})\],?\s*$", ln)
        if mm and mm.group(1) in parts:
            per.setdefault(mm.group(1), []).append(f"[{mm.group(2)}, {mm.group(3)}]")
        elif ln.strip():
            keep.append(ln)
    s = s[:i] + '\n'.join(keep) + ('\n' if keep else '') + s[j:]
    for r, rows in per.items():
        parts[r].append("for (const [i, cfg] of [\n  " + ',\n  '.join(rows) + "\n]) Object.assign(amudim['" + r + "'].scenes[i], cfg);")

    # 3. נתונים שעברו לחבילה של כל דף (data/<מסכת>/<ref>.js, build-pack.js) — מוחקים מ־taanit.html
    for name in ['WBW', 'PUNCT', 'TAKHLES', 'DAF_LINES', 'BEAT_SPAN', 'BEAT_LOC', 'DAF_SRC', 'WDICT', 'KEY_TERMS']:
        a = f'const {name} = '; i = s.index(a); j = scan_expr_end(s, i + len(a))
        s = s[:i] + f'/* {name}: נטען לפי דף (loader.js) */' + s[j:]
    # MISHNA / PAIRS (״זה מול זה״): כל דף מקבל רק את מה שהקטעים שלו צריכים
    PJ = json.load(open(os.path.join(ROOT, '.claude', 'out', 'pairs.json'), encoding='utf-8'))
    for name in ['MISHNA', 'PAIRS']:
        a = f'const {name} = '; i = s.index(a); j = scan_expr_end(s, i + len(a))
        s = s[:i] + f'const {name} = {{}};   /* נטען לפי דף (taanit-data) */' + s[j:]
        a = f'Object.assign({name}, {{'
        while a in s:
            i = s.index(a); j = scan_expr_end(s, i + len('Object.assign'))
            s = s[:i] + s[j:].lstrip('\n')
    for r in refs:
        names = sorted(set(re.findall(r"pair: '(\w+)'", '\n'.join(parts[r]))))
        if not names: continue
        P = {n: PJ['PAIRS'][n] for n in names if n in PJ['PAIRS']}
        M = {k: PJ['MISHNA'][k] for v in P.values() for k in (v.get('a'), v.get('b')) if k in PJ['MISHNA']}
        parts[r].insert(0, 'Object.assign(MISHNA, ' + json.dumps(M, ensure_ascii=False) + ');\nObject.assign(PAIRS, ' + json.dumps(P, ensure_ascii=False) + ');')
    # תגיות הסקריפטים: במקום קבצי הנתונים הגדולים — המפה, המילון והטוען
    TAGS = ['data/common.js', f'data/{MAS}/index.js', 'loader.js', 'explain.js']
    vs = {f: hashlib.md5(open(os.path.join(ROOT, f), 'rb').read()).hexdigest()[:8] for f in TAGS}
    new_tags = ''.join(f'<script src="{f}?v={vs[f]}"></script>\n' for f in TAGS)
    for t in ['tree-data.js', 'context-data.js', 'people-data.js', 'explain-data.js']:
        tag = f'<script src="{t}"></script>\n'
        if tag not in s: raise SystemExit('לא נמצא ' + tag)
        s = s.replace(tag, new_tags if t == 'tree-data.js' else '')

    # 5. כתיבה
    os.makedirs(DDIR, exist_ok=True)
    ver = {}
    for r in refs:
        body = (f"// ✳️ נוצר אוטומטית ע״י .claude/tools/build.py מתוך .claude/src/taanit.src.html — לא לערוך ביד.\n"
                f"// התוכן של דף {r}: נטען רק כשנכנסים לדף (loadPage ב־taanit.html).\n"
                + '\n\n'.join(parts[r]) + f"\n\npageLoaded('{r}');\n")
        open(os.path.join(DDIR, f'{r}.js'), 'w', encoding='utf-8').write(body)
        ver[r] = hashlib.md5(body.encode()).hexdigest()[:8]
    for f in os.listdir(DDIR):
        if f.endswith('.js') and f[:-3] not in ver: os.remove(os.path.join(DDIR, f))
    a = 'const DATA_V = {};'
    if a not in s: raise SystemExit('חסר "const DATA_V = {};" במקור')
    s = s.replace(a, 'const DATA_V = ' + json.dumps(ver) + ';')
    s = s.replace('<!-- ✳️ BUILD NOTE -->', '<!-- ✳️ הקובץ נוצר אוטומטית (.claude/tools/build.py). עורכים רק את המקור. -->')
    open(OUT, 'w', encoding='utf-8').write(s)
    # גרסה לפי תוכן בתגיות של שאר הדפים (tree/words/index), כדי שהטלפון לא יערבב קבצים ישנים וחדשים
    if MAS != 'taanit': tree_page()
    for pg in ['tree.html', 'words.html', 'index.html'] + ([f'tree-{MAS}.html'] if MAS != 'taanit' else []):
        P = os.path.join(ROOT, pg); t = open(P, encoding='utf-8').read()
        def stamp(m):
            f = m.group(2)
            if not os.path.exists(os.path.join(ROOT, f)): return m.group(0)
            return f'{m.group(1)}="{f}?v=' + hashlib.md5(open(os.path.join(ROOT, f), 'rb').read()).hexdigest()[:8] + '"'
        t2 = re.sub(r'(src)="((?:data/[\w/]+|loader|prefs|explain)\.js)(?:\?v=\w+)?"', stamp, t)
        if t2 != t: open(P, 'w', encoding='utf-8').write(t2)
    tot = sum(os.path.getsize(os.path.join(DDIR, f'{r}.js')) for r in refs)
    print(f'{MAS}.html {len(s.encode()) // 1024}KB · {MAS}-data: {len(refs)} דפים, {tot // 1024}KB')
    if MAS == 'taanit':   # שאר המסכתות: אותו קוד, הנתונים שלהן
        for m in sorted(MAS_CFG):
            if m != 'taanit' and os.path.exists(os.path.join(ROOT, '.claude', 'src', m, 'page.src.html')):
                subprocess.run([sys.executable, os.path.abspath(__file__)], check=True, env=dict(os.environ, GM_MAS=m))


if __name__ == '__main__':
    main()

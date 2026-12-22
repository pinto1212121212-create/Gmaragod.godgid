"""מסכת מגילה: כותב את כל המקורות של המסכת (.claude/src/megillah/*) מתוך הקבצים כאן (.claude/tools/megillah/<ref>.py).
שימוש:  python3 .claude/tools/megillah/gen.py   ואז   GM_MAS=megillah python3 .claude/tools/build.py
הסימונים על הצילום (DAF_LINES, DAF_SRC, BEAT_SPAN) נכתבים ע״י daf_tool (GM_MAS=megillah) ונשמרים כאן כמו שהם.
המסכת משתמשת בקוד של תענית (build.py ממזג), ועובדת על הצילום של הדף (בלי ״המהדורה שלנו״)."""
import glob, importlib.util, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SD = os.path.join(ROOT, '.claude', 'src', 'megillah'); os.makedirs(SD, exist_ok=True)
PAGE = os.path.join(SD, 'page.src.html')
J = lambda x: json.dumps(x, ensure_ascii=False)
q = lambda x: "'" + x.replace('\\', '\\\\').replace("'", "\\'") + "'"
old = open(PAGE, encoding='utf-8').read() if os.path.exists(PAGE) else ''
def keep(name):
    m = re.search(r'const %s = (\{.*?\});\n' % name, old, flags=re.S)
    return json.loads(m.group(1)) if m else {}
DAF_LINES, DAF_SRC, BEAT_SPAN = keep('DAF_LINES'), keep('DAF_SRC'), keep('BEAT_SPAN')

mods = []
for f in sorted([p for p in glob.glob(os.path.join(HERE, '*.py')) if re.match(r'^\d+[ab]\.py$', os.path.basename(p))], key=lambda p: (int(re.match(r'\d+', os.path.basename(p)).group()), p)):
    sp = importlib.util.spec_from_file_location('m', f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); mods.append(m)

out = ["// ✳️ נוצר ע״י .claude/tools/megillah/gen.py — הנתונים של מסכת מגילה. build.py ממזג אותם עם הקוד של תענית.",
       "const perakim = [\n  { num: 1, name: 'מגילה נקראת', start: 2, startAmud: 'a' },\n  { num: 2, name: 'הקורא את המגילה למפרע', start: 17, startAmud: 'a' },\n"
       "  { num: 3, name: 'הקורא עומד', start: 21, startAmud: 'a' },\n  { num: 4, name: 'בני העיר', start: 25, startAmud: 'b' }\n];\n"]
WBW, PUNCT, TAKHLES, CONTEXT, LOC, NAMES, BOX, RASHI = [], [], [], {}, {}, {}, {}, {}
TREE, SN, TOP, CX, PEOPLE = {}, {}, {}, {}, []
PS, PS_OF = {}, {}
RM = {'s': 'm', 'n': 'n', 'k': 'k', 'q': 'q', 'a': 'a', 'x': 'x'}
for D in mods:
    ref, S = D.REF, D.S; NAMES[ref] = D.NAME; BOX[ref] = D.PAGE_BOX
    keys = [(si, bi) for si, sc in enumerate(S) for bi in range(len(sc['beats']))]
    K = lambda si, bi: f'{ref}:{si}:{bi}'
    out.append(f"amudim['{ref}'].translation = [")
    for t in D.TRANS:
        out.append(f"  {{ type: 'section', title: {q(t[1])} }}," if t[0] == 'section' else f"  {{ type: 'quote', aramaic: {q(t[1])},\n    translation: {q(t[2])} }},")
    out += ['];\n', f"amudim['{ref}'].rashi = ["] + [f"  {{ dh: {q(e[0])}, content: {q('<p>' + e[1] + '</p>')} }}," for k in D.RASHI for e in D.RASHI[k]] + ['];\n']
    out += [f"amudim['{ref}'].tosafot = ["] + [f"  {{ dh: {q(t[1])}, content: {q('<p>' + t[2] + '</p>')} }}," for t in D.TOS] + ['];\n', f"amudim['{ref}'].scenes = ["]
    for sc in S:
        bl = ',\n'.join(f"      [{q(b[0])}, {q(b[1])}, {q(b[2])}]" for b in sc['beats'])
        out.append(f"  {{ tag: {q(sc['tag'])}, title: {q(sc['title'])},\n    beats: [\n{bl}\n    ],\n    viz: {sc['viz']},\n    bottom: {q(sc['bottom'])} }},")
    out.append("  { tag: 'חזרה', title: 'שאלות <span class=\"accent\">לחזרה</span>', beats: [],\n    quiz: [\n" + ',\n'.join(f"      [{q(a)}, {q(b)}]" for a, b in D.QUIZ) + "\n    ] }\n];\n")
    for si, bi in keys:
        b = S[si]['beats'][bi]
        PUNCT.append(f"{q(K(si, bi))}: {q(b[3])},"); WBW.append(f"{q(K(si, bi))}: {q(b[4])},"); TAKHLES.append(f"{q(K(si, bi))}: {q(b[5])},")
        CONTEXT[K(si, bi)] = b[6]
        for h in re.findall(r'\(([^()]+ [א-ת״׳]+, [א-ת״׳]+)\)', b[3]):   # (אסתר ט, יט)
            ch = h.rsplit(',', 1)[0].strip()
            if ch in getattr(D, 'PSUK', {}): PS_OF.setdefault(K(si, bi), []).append([h, ch])
    LOC[ref] = {str(si): [[0, 0, 0, 1]] * len(sc['beats']) for si, sc in enumerate(S)}
    for k, v in D.RASHI.items(): RASHI[k] = v
    PS.update(getattr(D, 'PSUK', {}))
    order = []
    def node(k, ch):
        order.append(k); si, bi = map(int, k.split(':')); b = S[si]['beats'][bi]; t, e = D.NODE[k]
        if len(re.sub(r'<[^>]+>', '', e).split()) <= 3 and b[5]: e = b[5]   # הסבר של מילה־שתיים (״פסוק.״) — לוקחים את ה״בתכלס״ של השלב
        n = {'r': 'c' if 'מסקנה' in b[1] else RM[b[0]], 'w': b[1], 't': t, 'e': e, 's': si}
        if ch: n['k'] = [node(c2, cc) for c2, cc in ch]
        return n
    roots = [node(k, ch) for k, ch in D.TREE_SHAPE]
    assert order == [f'{si}:{bi}' for si, bi in keys], 'סדר העץ חייב להיות סדר השלבים'
    assert len(D.TOP) == len(D.TREE_SHAPE) and len(D.SN) == len(S) + 1
    TREE[ref] = {'title': D.NAME, 'sum': D.TITLE_SUM, 'roots': roots}; SN[ref] = D.SN; TOP[ref] = D.TOP
    CX[ref] = [f'{ref}:{k}' for k in order]; PEOPLE.append(D.PEOPLE)

out.append('const AMUD_NAME = ' + J(NAMES) + ';')
out.append('const PAGE_BOX = ' + J(BOX) + ';')
out.append('const MG_START = new Set(' + J([k for m in mods for k in getattr(m, 'MG_START', [])]) + ');')
for nm, rows in (('WBW', WBW), ('PUNCT', PUNCT), ('TAKHLES', TAKHLES)):
    out.append(f'const {nm} = {{\n' + '\n'.join(rows) + '\n};')
for nm, v in (('DAF_LINES', DAF_LINES), ('BEAT_SPAN', BEAT_SPAN), ('BEAT_LOC', LOC), ('DAF_SRC', DAF_SRC)):
    out.append(f'const {nm} = ' + J(v) + ';')
out.append('const MISHNA = {};\nconst PAIRS = {};\nfor (const [ref, i, cfg] of [\n]) Object.assign(amudim[ref].scenes[i], cfg);\n')
open(PAGE, 'w', encoding='utf-8').write('\n'.join(out))
W = lambda f, s: open(os.path.join(SD, f), 'w', encoding='utf-8').write('// ✳️ נוצר ע״י .claude/tools/megillah/gen.py — מסכת מגילה.\n' + s)
W('tree-data.js', f'const TREE = {J(TREE)};\nconst SECTION_NAMES = {J(SN)};\nconst SUGYA_TOPIC = {J(TOP)};\nconst TREE_CX = {J(CX)};\n')
W('context-data.js', f'const CONTEXT = {J(CONTEXT)};\n')
W('people-data.js', 'const PEOPLE = {\n' + ''.join(PEOPLE) + '};\n')
W('rashi-data.js', f'const RASHI_AT = {J(RASHI)};\n')
EX, EXT = {}, {}
for m in mods: EX.update(getattr(m, 'EXPLAIN', {})); EXT.update(getattr(m, 'EXPLAIN_TITLE', {}))
W('explain-data.js', f'const EXPLAIN = {J(EX)};\nconst EXPLAIN_TITLE = {J(EXT)};\n')
W('psuk-data.js', f'const PSUK = {J(PS)};\nconst PSUK_OF = {J(PS_OF)};\n')
print('ok', ', '.join(f'{m.REF}: {sum(len(s["beats"]) for s in m.S)} שלבים' for m in mods))

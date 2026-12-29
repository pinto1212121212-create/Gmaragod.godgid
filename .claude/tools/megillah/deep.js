// בדיקה עמוקה: כל קטע בדף המלא — כל שלב מסומן, בתוך הצילום, בלי חפיפה; וכל צומת בעץ נפתח.
//   node .claude/tools/megillah/deep.js 27a 27b ...
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = process.cwd();
const srv = http.createServer((q, r) => {
  let f = path.join(root, decodeURIComponent(q.url.split('?')[0].split('#')[0])); if (f.endsWith('/')) f += 'index.html';
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; }
    r.writeHead(200, { 'Content-Type': ({ html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', webmanifest: 'application/manifest+json', png: 'image/png', ttf: 'font/ttf' })[f.split('.').pop()] || 'image/jpeg' }); r.end(d); });
}).listen(8799);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 412, height: 915 } });
  const errs = []; p.on('pageerror', e => errs.push(p.url().split('/').pop() + ': ' + e.message)); p.on('requestfailed', r => { if (!/fonts\.g/.test(r.url())) errs.push('לא נטען: ' + r.url()); });
  await p.addInitScript(() => { try { localStorage.setItem('gemara:help', '1'); } catch (e) {} });
  const U = 'http://localhost:8799/';
  for (const ref of process.argv.slice(2)) {
    const bad = [];
    await p.goto('about:blank'); await p.goto(U + 'megillah.html#' + ref + '-0'); await p.waitForTimeout(2500);
    const n = await p.evaluate(r => amudim[r].scenes.length, ref);
    for (let si = 0; si < n; si++) {
      const res = await p.evaluate(async ([r, si]) => {
        const out = [];
        const sc = amudim[r].scenes[si]; const loc = (BEAT_LOC[r] || {})[si] || [];
        const want = sc.beats.map((x, i) => i).filter(i => loc[i]);
        if (!want.length) return { skip: 1 };
        state.sceneIdx = si; const S = amudim[r].scenes[si]; if (!S.src) return { err: ['אין src'] }; openPhoto(S.src.ref, S.src.box); await new Promise(z => setTimeout(z, 700));
        const full = document.querySelector('#poWrap .po-full'); if (!full) return { err: ['אין po-full'] };
        const F = full.getBoundingClientRect();
        const hl = [...document.querySelectorAll('#poWrap .po-hl')];
        const byK = {}; hl.forEach(h => { (byK[h.dataset.k] = byK[h.dataset.k] || []).push(h.getBoundingClientRect()); });
        if (PO.list.length !== want.length) out.push(`PO.list ${PO.list.length} ≠ ${want.length}`);
        PO.list.forEach((x, k) => { const R = byK[k] || []; if (!R.length) out.push(`שלב ${x.bi} בלי סימון`);
          R.forEach(q => { if (q.width < 3 || q.height < 3) out.push(`שלב ${x.bi} סימון זעיר`); if (q.left < F.left - 2 || q.right > F.right + 2 || q.top < F.top - 2 || q.bottom > F.bottom + 2) out.push(`שלב ${x.bi} מחוץ לצילום`); }); });
        // חפיפה בין שלבים
        const ks = Object.keys(byK);
        for (let a = 0; a < ks.length; a++) for (let c = a + 1; c < ks.length; c++) for (const A of byK[ks[a]]) for (const B of byK[ks[c]]) {
          const ix = Math.min(A.right, B.right) - Math.max(A.left, B.left), iy = Math.min(A.bottom, B.bottom) - Math.max(A.top, B.top);
          if (ix > 4 && iy > A.height * 0.5) out.push(`חפיפה ${PO.list[ks[a]].bi}/${PO.list[ks[c]].bi}`); }
        for (let k = 0; k < PO.list.length; k++) { poSelect(k, true); const t = document.getElementById('poCall').textContent.trim(); if (t.length < 10) out.push(`בועה ריקה ${k}`); }
        return { err: out };
      }, [ref, si]);
      if (res.err && res.err.length) bad.push(`קטע ${si}: ` + [...new Set(res.err)].join(', '));
    }
    // עץ
    await p.goto('about:blank'); await p.goto(U + 'tree-megillah.html#' + ref + '-0'); await p.waitForTimeout(2500);
    const tr = await p.evaluate(() => document.querySelectorAll('.node, [data-seq], g.n').length);
    if (!tr) bad.push('עץ ריק');
    console.log(ref, bad.length ? '\n  ' + bad.join('\n  ') : '✓', '· צמתים בעץ:', tr);
  }
  console.log(errs.join('\n') || 'אין שגיאות JS');
  await b.close(); srv.close();
})();

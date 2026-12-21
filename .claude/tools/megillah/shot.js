// בדיקת מסכת מגילה בדפדפן (כמו check.js): שגיאות JS, צילומי מסך של דף הלימוד, הדף המלא והעץ.
//   node .claude/tools/megillah/shot.js [רוחב] [גובה]    → .claude/out/meg-*.png
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = process.cwd(), out = path.join(root, '.claude', 'out');
fs.mkdirSync(out, { recursive: true });
const srv = http.createServer((q, r) => {
  let f = path.join(root, decodeURIComponent(q.url.split('?')[0].split('#')[0])); if (f.endsWith('/')) f += 'index.html';
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; }
    r.writeHead(200, { 'Content-Type': ({ html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', webmanifest: 'application/manifest+json', png: 'image/png', ttf: 'font/ttf' })[f.split('.').pop()] || 'image/jpeg' }); r.end(d); });
}).listen(8798);
(async () => {
  const W = +(process.argv[2] || 412), H = +(process.argv[3] || 915);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: H } });
  const errs = []; p.on('pageerror', e => errs.push(p.url().split('/').pop() + ': ' + e.message)); p.on('requestfailed', r => errs.push('לא נטען: ' + r.url()));
  const U = 'http://localhost:8798/';
  await p.addInitScript(() => { try { localStorage.setItem('gemara:help', '1'); if (sessionStorage.getItem('t:reg')) { localStorage.setItem('gemara:pomode2', '0'); sessionStorage.setItem('gemara:pomode3', '0'); } } catch (e) {} });
  const go = async (u, f, wait = 2500) => { await p.goto('about:blank'); await p.goto(U + u); await p.waitForTimeout(wait); await p.screenshot({ path: path.join(out, `meg-${f}-${W}.png`) }); };
  await go('megillah.html#16b-0', 'full');            // ברירת המחדל: הדף המלא עם הסימונים
  await p.evaluate(() => { sessionStorage.setItem('t:reg', '1'); });
  await go('megillah.html#16b-3', 'learn');
  const hs = await p.evaluate(() => document.querySelectorAll('.hl, .bm, mark.hlw, .daf-src .mk, .daf-src [class*="hl"]').length);
  const hx = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  await go('tree-megillah.html#16b-4', 'tree');
  await go('index.html', 'home', 1200);
  console.log('סימונים בצילום:', hs, '· גלילה אופקית:', hx);
  console.log(errs.join('\n') || 'אין שגיאות');
  await b.close(); srv.close();
})();

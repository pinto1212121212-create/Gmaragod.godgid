// 📲 Service worker: האתר נפתח גם בלי אינטרנט, ונטען מהר.
// קוד ונתונים (html/js/css): קודם מהרשת (תמיד הגרסה החדשה), ואם אין רשת — מהשמור.
// תמונות (צילומי דף, איורים, אייקונים): קודם מהשמור, כי הן כמעט לא משתנות; מתעדכנות ברקע.
// שינוי גדול במבנה? מעלים את VERSION.
// צילומי הדפים נשמרים במטמון קבוע (IMG) שלא נמחק בעדכון — כל צילום נשמר לפי הגרסה שלו (?i=), כך שצילום שהוחלף נטען מחדש ממילא.
// (לפני כן כל עדכון של האתר מחק את כל הצילומים מהטלפון, והדף המלא נטען שוב מהרשת.)
const VERSION = 'v191', IMG = 'img-keep';
const CORE = ['./', 'index.html', 'taanit.html', 'tree.html', 'words.html', 'hitbodedut.html', 'theme.css', 'vip.css', 'prefs.js', 'loader.js', 'explain.js', 'fonts/gm2.ttf',
  'data/common.js', 'data/taanit/index.js', 'data/taanit/words.js', 'manifest.webmanifest', 'icons/icon-192.png',
  // מסכת מגילה (על הצילום של הדף עצמו)
  'megillah.html', 'tree-megillah.html', 'data/megillah/index.js'];
const MEG = ['2a', '2b', '3a', '3b', '4a', '4b', '5a', '5b', '6a', '6b', '7a', '7b', '8a', '8b', '9a', '9b', '10a', '10b', '11a', '11b', '12a', '12b', '13a', '13b', '14a', '14b', '15a', '15b', '16a', '16b', '17a', '17b', '18a', '18b', '19a', '19b', '20a', '20b', '21a', '21b', '22a', '22b', '23a', '23b', '24a', '24b', '25a', '25b', '26a', '26b', '27a', '27b', '28a', '28b', '29a', '29b', '30a', '30b', '31a', '31b', '32a'];   // הדפים הבנויים במגילה
// רשימת הדפים הבנויים — מהמפה של המסכת (MAS), כך שאין צורך לעדכן כאן כשמוסיפים דף
let PAGES = []; try { importScripts('data/taanit/index.js'); PAGES = MAS.refs; } catch (e) {}
self.addEventListener('install', e => {
  e.waitUntil(caches.open('core-' + VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
  caches.open(IMG).then(c => Promise.all(PAGES.map(p => c.add('taanit-img/' + p + '-full.jpg' + (MAS.iv && MAS.iv[p] ? '?i=' + MAS.iv[p] : '')).catch(() => {}))));
  // התוכן של כל דף (taanit-data/ + data/<מסכת>/) — נשמר מראש ברקע, כדי שכל הדפים ייפתחו גם בלי אינטרנט
  // (אחד אחרי השני ולאט — 100 בקשות בבת אחת חסמו בטלפון את הצילום שעל המסך אחרי כל עדכון)
  const urls = PAGES.flatMap(p => ['taanit-data/' + p + '.js', 'data/taanit/' + p + '.js']).concat(MEG.flatMap(p => ['megillah-data/' + p + '.js', 'data/megillah/' + p + '.js']));
  caches.open('core-' + VERSION).then(async c => { for (const u of urls) { await c.add(u).catch(() => {}); await new Promise(z => setTimeout(z, 400)); } });
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== IMG && !k.endsWith(VERSION)).map(k => caches.delete(k))))
    .then(() => caches.open(IMG)).then(c => c.keys().then(ks => Promise.all(ks.slice(0, Math.max(0, ks.length - 600)).map(k => c.delete(k)))))   // לא לגדול בלי סוף: נשארים 600 האחרונים
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin || r.cache === 'no-store') return;
  if (/\.(jpe?g|png|webp)$/i.test(u.pathname)) {
    // צילום עם גרסה (?i=...): רק העותק של אותה גרסה. צילום שהוחלף מקבל גרסה חדשה — ולכן נטען מהרשת ולא מהשמור הישן
    const ver = u.searchParams.get('i'), key = u.origin + u.pathname + (ver ? '?i=' + ver : '');
    e.respondWith(caches.open(IMG).then(async c => {
      // ?r=... = ניסיון חוזר אחרי צילום שלא נטען / הוצג לבן: לא מהשמור (אולי העותק שם פגום) — מהרשת, ומחליפים את השמור
      const retry = u.searchParams.has('r'), hit = retry ? null : await c.match(key);
      // רשת שנתקעה (קורה בטלפון): לא מחכים לנצח — אחרי 15 שניות בלי תשובה מוותרים, והדף מנסה שוב
      const ac = new AbortController(), to = setTimeout(() => ac.abort(), 15000);
      const net = fetch(retry ? new Request(r.url, { cache: 'reload', signal: ac.signal }) : new Request(r, { signal: ac.signal })).finally(() => clearTimeout(to)).then(res => { if (res.ok && /^image\//.test(res.headers.get('content-type') || '')) c.put(new Request(key), res.clone()); return res; })
        .catch(() => hit || caches.match(r, { ignoreSearch: true }).then(m => m || Response.error()));
      return hit || net;
    }));
    return;
  }
  // קוד ונתונים: תמיד בודקים מול השרת (cache: 'no-cache'), כדי שגרסה חדשה תגיע מיד ולא אחרי 10 דקות של מטמון הדפדפן
  e.respondWith(fetch(u.href, { cache: 'no-cache', credentials: 'same-origin' }).then(res => {
    if (res.ok) { const cp = res.clone(); caches.open('core-' + VERSION).then(c => c.put(r, cp)); }
    return res;
  }).catch(() => caches.match(r, { ignoreSearch: true }).then(m => m || caches.match('index.html'))));
});

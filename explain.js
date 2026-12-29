// 🖼️ ההסברים המאוירים — הקוד (משותף לדף הלימוד ולעץ). הנתונים (EXPLAIN, EXPLAIN_TITLE) נטענים לפי דף (loader.js).
const EXV = {"10a-erets":"28c94a74","10a-shoalin":"3b0b2f0e","10b-derech":"4e37c0a4","11a-nazir":"1bcbdf84","11a-tzaar":"80f173b3","11b-shaot":"2e852bd3","12a-ochel":"94209ac0","12a-shkia":"37e13eed","2a-gevurot":"b079d769","2a-mishna":"80678cae","2b-lulav":"e39fbfde","2b-mayim":"45bcb03f","3a-mi":"7f08479b","3a-nisuch":"ce0b0912","3b-machzirin":"f1b63cee","4a-ein":"53ce3c2f","4b-halacha":"5bde469f","4b-ramin":"c11cc6c0","4b-trei":"47e279c8","5a-yoel":"22248f2a","5b-shmuel":"2502b8fe","5b-yaakov":"b7dc06ab","6a-revios":"835b2cd1","6a-yoreh":"2f4dc52d","6b-bracha":"ba1feaf8","6b-kelala":"d0d20a86","6b-sheniya":"bf51719d","7a-gadol":"87e6c5df","7a-hagun":"e3578c13","7a-meshalim":"8448fc07","7b-neetzarin":"8a39a430","8a-barzel":"2ea0a348","8a-tefila":"25aeffd2","8b-tefila":"4eac047b","9a-maaser":"758dd380","9a-parnasim":"4e1118b5","9b-mayim":"9f2ae8ca","meg-10a-chonyo":"c9301fd2","meg-10a-tanaei":"77f0aaae","meg-10b-petichta":"fa320a91","meg-10b-vayehi":"04b8266a","meg-10b-yasis":"04b20ced","meg-11a-hu":"20b415df","meg-11a-maastim":"3d134d14","meg-11a-medinot":"fcdcdb95","meg-11a-petichot":"68445a6f","meg-11b-ketzot":"33b65398","meg-11b-shivim":"5df27f9d","meg-12a-mishte":"087f4dc5","meg-12a-rashby":"182d3fa7","meg-12a-shivim":"1c008aaa","meg-12b-korbanot":"9cd169e1","meg-12b-mordechai":"f53ded50","meg-12b-vashti":"f658a24f","meg-13a-batya":"ec48aa5a","meg-13a-ester":"1dce5c21","meg-13b-bigtan":"610e6ba5","meg-13b-haman":"69b4c3e0","meg-13b-rachel":"347a1bae","meg-14a-hallel":"402b47e0","meg-14a-neviot":"4f092aea","meg-14b-avigayil":"8d5e8d35","meg-14b-chulda":"1224be9f","meg-14b-rachav":"01bd934d","meg-15a-hatach":"b6e4eb19","meg-15a-hedyot":"3a5a4119","meg-15a-malachi":"ebbbb61e","meg-15a-navi":"0fc0eecc","meg-15b-atara":"99aeb9fd","meg-15b-haman":"5e428521","meg-15b-layla":"5124b56d","meg-15b-sharvit":"c12be0f0","meg-16a-bat":"8f141d1c","meg-16a-charvona":"95aa5a25","meg-16a-kemitza":"880984b6","meg-16b-asarat":"7b97e2c7","meg-16b-talmud":"fbb69ddc","meg-16b-yosef":"2e5c2879","meg-17a-hakore":"f8f13c2c","meg-17a-shanim":"4f418d13","meg-17b-lashon":"0f096b96","meg-17b-tefila":"cb8783d4","meg-18a-lashon":"10ac9e3b","meg-18a-seder":"d637e47e","meg-18b-ktav":"ac378ca5","meg-18b-sirugin":"b41c6f57","meg-19a-ir":"d7a14242","meg-19a-mehechan":"ece37fe4","meg-19b-cheresh":"076fd1a4","meg-20a-dideh":"df6baa26","meg-20a-yom":"af5cafbb","meg-20b-kolhayom":"a2a44516","meg-20b-shachar":"8e8e4e3c","meg-21a-amida":"f83e3b98","meg-21a-klal":"a1db5807","meg-21a-olim":"914baa34","meg-21b-bracha":"309463b0","meg-21b-keneged":"b7c11bd8","meg-21b-kore":"931d87d4","meg-21b-rosh":"50e91e37","meg-22a-doleg":"b15ce10d","meg-22a-meshayrin":"53883100","meg-22a-rav":"bce0d142","meg-22b-kida":"70086ce4","meg-22b-nefila":"4ad5c9e5","meg-22b-olim":"6323bba8","meg-23a-keneged":"3268685b","meg-23a-maftir":"a46a1d90","meg-23a-olim":"3b18731e","meg-23b-asara":"7e12ccea","meg-23b-haftara":"068fba2d","meg-23b-karkaot":"760b3a76","meg-24a-dilug":"65a56d3b","meg-24a-maftir":"f80ede5b","meg-24b-mumin":"9473737e","meg-24b-suma":"55b92827","meg-24b-tefilin":"1604ef0d","meg-25a-meshatkin":"4c577c55","meg-25a-nikra":"6b4f71cf","meg-25a-yira":"8ef59516","meg-25b-letzanuta":"e74bba54","meg-25b-nikra":"28111b90","meg-26a-kdusha":"4de46e57","meg-26a-yerushalayim":"c1d7bdde","meg-26b-kdushat":"3d59ab17","meg-26b-tashmish":"3dfeb2b0","meg-27a-motar":"628c5b68","meg-27a-tora":"332ccdeb","meg-27b-arichut":"2728c906","meg-27b-mechira":"68bbaa2f","meg-28a-arichut":"7dc76d2c","meg-28a-rasha":"c9378ec5","meg-28b-hesped":"69e21d8d","meg-28b-kalut":"4401fa27","meg-29a-parshiot":"ef723e01","meg-29a-shechina":"744a4558","meg-29b-shkalim":"6b0c39eb","meg-29b-torot":"2b3ca8dc","meg-2a-kesad":"eacadc11","meg-2a-yochanan":"93dd9772","meg-2a-zmanim":"49dd531a","meg-2b-medina":"aaf6361b","meg-2b-mukafin":"a7439653","meg-2b-veima":"dbd5bc61","meg-2b-yehuda":"c6d4901a","meg-30a-kefila":"f1572589","meg-30a-rav":"73ce39c0","meg-30b-taanit":"fa0b7d9d","meg-31a-anvetanuto":"43532e64","meg-31a-moadim":"2578c0b9","meg-31b-klalot":"ba58c32c","meg-31b-maamadot":"c7c97e25","meg-32a-golel":"fafeebca","meg-32a-siyum":"2ba3d6ce","meg-3a-targum":"8017ed13","meg-3a-yehoshua":"97a390b9","meg-3b-adif":"428c3bb8","meg-3b-kerach":"8a2767f2","meg-4a-layla":"2cefde35","meg-4a-lud":"49358e5d","meg-4b-erev":"85721d23","meg-4b-shabbat":"a88c7be4","meg-4b-shachar":"76a5e30b","meg-5a-chagiga":"72872773","meg-5a-meacharin":"f41ec9e5","meg-5a-yachid":"a619fcb3","meg-5b-netia":"28d27a38","meg-5b-tveria":"ee07d412","meg-6a-tveria":"04334ed0","meg-6a-zevulun":"2bc18df9","meg-6b-adar":"60e7d85e","meg-6b-rasha":"098e14f3","meg-7a-ksav":"f91b891a","meg-7a-ruach":"df995230","meg-7b-einbein":"0acd6a1f","meg-7b-seuda":"e7ed7c1b","meg-8a-einbein":"898ff9de","meg-8a-zav":"c5384566","meg-8b-metzora":"ee3c69eb","meg-8b-mizovo":"dbd15b44","meg-9a-gofen":"6daacffd","meg-9a-talmai":"b2aabc3f","meg-9b-bama":"9614fe0b","meg-9b-kohen":"a7a62fde","rabba-4b":"6a80c7c5","yosef-4b":"e206ecf6"};
const exSrc = n => `explain/${n}.jpg` + (EXV[n] ? `?i=${EXV[n]}` : '');
function explainCardN(n) {
  return `<button type="button" class="ex-card" onclick="openExplain('${n}')"><span class="ex-thumb"><img src="${exSrc(n)}" loading="lazy" alt=""></span><span class="ex-t"><b>הסבר מאויר</b><small>${EXPLAIN_TITLE[n] || ''} · כל הסוגיה צעד אחר צעד</small></span><span class="ex-go">פתח ←</span></button>`;
}
function explainCard(ref, si) { const n = EXPLAIN[`${ref}:${si}`]; return n ? explainCardN(n) : ''; }
// בעץ: האיור של הקטע של הצומת, ואחריו האיורים של שאר הקטעים באותה סוגיה (אותו שורש)
function explainNames(ref, node) {
  const roots = (typeof TREE !== 'undefined' && TREE[ref]) ? TREE[ref].roots : [];
  const has = x => x === node || (x.k || []).some(has);
  const root = roots.find(has), ss = [node.s];
  if (root) { const w = x => { ss.push(x.s); (x.k || []).forEach(w); }; w(root); }
  return [...new Set(ss.map(s => EXPLAIN[`${ref}:${s}`]).filter(Boolean))];
}
function explainTree(ref, node) { return explainNames(ref, node).map(explainCardN).join(''); }
function openExplain(n) {
  if (!/^[\w-]+$/.test(n)) return;
  let v = document.getElementById('exView');
  if (!v) {
    v = document.createElement('div'); v.id = 'exView'; v.className = 'ex-view';
    v.innerHTML = '<div class="ex-bar"><button type="button" class="ex-x" aria-label="סגור">✕</button><span class="ex-h"></span><button type="button" class="ex-z" aria-label="הגדלה">⌕</button></div><div class="ex-scroll"><img alt="הסבר מאויר"></div>';
    document.body.appendChild(v);
    v.querySelector('.ex-x').onclick = closeExplain;
    v.querySelector('.ex-z').onclick = () => exZoom(EXZ.z < 1.9 ? 2 : EXZ.z < 2.9 ? 3 : 1);
    exPinchBind(v.querySelector('.ex-scroll'));
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && v.classList.contains('on')) closeExplain(); });
  }
  v.querySelector('.ex-h').textContent = EXPLAIN_TITLE[n] || 'הסבר מאויר';
  v.querySelector("img").src = exSrc(n);
  exZoom(1); v.querySelector('.ex-scroll').scrollTop = 0;
  v.classList.add('on'); document.documentElement.classList.add('ex-open');
}
function closeExplain() { const v = document.getElementById('exView'); if (v) v.classList.remove('on'); document.documentElement.classList.remove('ex-open'); }

// 🔍 הגדלה בצביטה (שתי אצבעות), הקשה כפולה, או הכפתור 🔍. רק התמונה גדלה, והנקודה שבין האצבעות נשארת במקומה.
const EXZ = { z: 1 };
function exZoom(z, cx, cy) {
  const v = document.getElementById('exView'); if (!v) return;
  const sc = v.querySelector('.ex-scroll'), img = sc.querySelector('img');
  z = Math.max(1, Math.min(4, z));
  const r = sc.getBoundingClientRect();
  if (cx == null) { cx = r.left + r.width / 2; cy = r.top + r.height / 2; }
  const px = sc.scrollLeft + (cx - r.left), py = sc.scrollTop + (cy - r.top), k = z / EXZ.z;
  EXZ.z = z; img.style.width = (z * 100) + '%'; img.style.maxWidth = z > 1 ? 'none' : '';
  sc.scrollLeft = px * k - (cx - r.left); sc.scrollTop = py * k - (cy - r.top);
  v.classList.toggle('zoom', z > 1);
  const b = v.querySelector('.ex-z'); if (b) b.textContent = z > 1 ? Math.round(z * 10) / 10 + '×' : '⌕';
}
function exPinchBind(sc) {
  let d0 = 0, z0 = 1, lastTap = 0;
  const dist = t => Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY);
  sc.addEventListener('touchstart', e => {
    if (e.touches.length === 2) { d0 = dist(e.touches); z0 = EXZ.z; e.preventDefault(); }
    else if (e.touches.length === 1) {
      const now = Date.now(), t = e.touches[0];
      if (now - lastTap < 300) { exZoom(EXZ.z > 1 ? 1 : 2.5, t.clientX, t.clientY); e.preventDefault(); lastTap = 0; } else lastTap = now;
    }
  }, { passive: false });
  sc.addEventListener('touchmove', e => {
    if (e.touches.length === 2 && d0) {
      e.preventDefault();
      const t = e.touches; exZoom(z0 * dist(t) / d0, (t[0].clientX + t[1].clientX) / 2, (t[0].clientY + t[1].clientY) / 2);
    }
  }, { passive: false });
  sc.addEventListener('touchend', e => { if (e.touches.length < 2) d0 = 0; });
  // מחשב: Ctrl + גלגלת (וגם צביטה במשטח מגע)
  sc.addEventListener('wheel', e => { if (!e.ctrlKey) return; e.preventDefault(); exZoom(EXZ.z * (e.deltaY < 0 ? 1.15 : 1 / 1.15), e.clientX, e.clientY); }, { passive: false });
}

const $ = i => document.getElementById(i), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), calm = matchMedia('(prefers-reduced-motion:reduce)').matches, wait = ms => new Promise(r => setTimeout(r, calm ? 10 : ms));
let state = 'ask', cur = null; const set = s => { state = document.body.dataset.s = s; };
/* ---------- ความกว้างข้อความ วัดจากตัวหนังสือจริงบนหน้า ---------- */
const ruler = $('rl').firstChild, wc = new Map();
const tw = (s, z, wt = 500) => { const k = wt + '/' + z + s; if (!wc.has(k)) { ruler.style.font = `${wt} ${z}px Mali`; ruler.textContent = s; wc.set(k, ruler.getBoundingClientRect().width); } return wc.get(k); };
document.fonts.addEventListener && document.fonts.addEventListener('loadingdone', () => { wc.clear(); if (cur) fit(); });
function lines(s, z, w) { // ตัดบรรทัดภาษาไทยตามคำ เลือกจุดที่มีช่องว่างก่อน
  const seg = window.Intl && Intl.Segmenter ? x => Array.from(new Intl.Segmenter('th', { granularity: 'word' }).segment(x), a => a.segment) : x => x.split(/(\s+)/), out = [];
  for (const p of s.split('\n')) {
    const k = seg(p), n = k.length, best = [[0, 0]], full = tw(p, z), goal = Math.min(w, full / Math.ceil(full / w) * 1.03);
    for (let j = 1; j <= n; j++) for (let i = j - 1; i >= 0; i--) { const l = tw(k.slice(i, j).join('').trim(), z); if (l > w && i < j - 1) break; if (!best[i]) continue; const v = best[i][0] + ((goal - l) / w) ** 2 + .02 + (j < n && k[j].trim() && k[j - 1].trim() ? .9 : 0) + (j < n && k[j].trim() === 'ๆ' ? 9 : 0) + (j < n && k[j].trim() && /^(ความ|การ|ของ|ที่|และ|ให้|ขอ|แบบ|พี่|เรื่อง|วัน|ไม่|คน|ใน|หลาย|รอบ)$/.test(k[j - 1]) ? 3 : 0) + (j < n && /^(นี้|นั้น|นะ|เลย|ไว้|ไป|บ้าง|เนอะ|ตัว)$/.test(k[j]) ? 3 : 0); if (!best[j] || v < best[j][0]) best[j] = [v, i]; }
    const r = []; for (let j = n; j > 0; j = best[j][1]) r.unshift(k.slice(best[j][1], j).join('').trim()); out.push(...r.filter(Boolean));
  }
  return out;
}

/* ---------- ชื่อกับข้อความ ---------- */
const norm = s => s.normalize('NFC').toLowerCase().replace(/[\s.\-_~!'"’]+/g, ''), b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const mem = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem('nl_' + k)); localStorage.setItem('nl_' + k, JSON.stringify(v)); } catch (e) {} return null; };
async function special(n) { // ข้อความเฉพาะคนเข้ารหัสด้วยชื่อ เปิดได้เมื่อพิมพ์ชื่อตรง
  if (!window.crypto || !crypto.subtle) return null; const e = new TextEncoder(), k = await crypto.subtle.importKey('raw', e.encode(n), 'PBKDF2', false, ['deriveBits']), b = new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: e.encode('nino-newyear-2027'), iterations: 60000 }, k, 384));
  const m = SPECIAL[Array.from(b.slice(0, 16), x => x.toString(16).padStart(2, '0')).join('')]; if (!m) return null; const a = await crypto.subtle.importKey('raw', b.slice(16), 'AES-GCM', false, ['decrypt']);
  return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b64(m.iv) }, a, b64(m.d)))).text;
}
function any() { let u = mem('used') || []; if (u.length >= WISHES.length) u = u.slice(-1); const f = WISHES.map((_, i) => i).filter(i => !u.includes(i)), i = f[Math.random() * f.length | 0]; mem('used', [...u, i]); return WISHES[i]; }
async function wish(nm) { // พิมพ์ชื่อเดิมซ้ำ สลับข้อความเฉพาะคนกับข้อความทั่วไป
  const n = norm(nm), base = n.replace(/^(พี่|น้อง)(?=.)/, ''); let s = null; for (const v of new Set([n, base])) if (!s) try { s = await special(v); } catch (e) {}
  if (!s) return { name: nm, text: any() }; const seen = mem('seen') || {}, c = seen[base] || 0; seen[base] = c + 1; mem('seen', seen); return c % 2 ? { name: nm, text: any() } : { name: nm, text: s, special: true };
}

/* ---------- เปิดซอง ---------- */
function fit(write) { // ย่อตัวหนังสือจนพอดีกระดาษ
  const m = $('let'), x = $('tx'), cs = getComputedStyle(m), w = m.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight), room = parseFloat(cs.maxHeight) || innerHeight - 96; let z = cl(innerHeight * .0275, 17, 23);
  for (;; z -= .5) { x.style.fontSize = z + 'px'; x.replaceChildren(...lines(cur.text, z, w - 2).map((l, i) => { const s = document.createElement('span'); s.textContent = l; if (write && !calm) { s.className = 'w'; s.style.animationDelay = 1 + i * .5 + 's'; } return s; })); if (m.scrollHeight <= room + 1 || z <= 13.5) break; }
  const n = x.children.length; for (const [e, d] of [[$('nm'), .4], [$('fr'), 1.1 + n * .5]]) { e.className = write && !calm ? 'w' : ''; e.style.animationDelay = d + 's'; }
}
function hearts() { if (calm) return; const b = $('seal').getBoundingClientRect(); for (let i = 0; i < 12; i++) { const h = document.createElement('i'), a = -Math.PI / 2 + (i / 11 - .5) * 2.7, r = 70 + Math.random() * 70; h.className = 'h'; h.style.left = b.x + b.width / 2 - 7 + 'px'; h.style.top = b.y + b.height / 2 - 7 + 'px'; if (i % 3) h.style.background = i % 3 === 1 ? '#f28a99' : '#fffdf8'; document.body.append(h); h.animate([{ transform: 'scale(.3)' }, { transform: `translate(${Math.cos(a) * r}px,${Math.sin(a) * r}px) rotate(${(Math.random() - .5) * 90}deg)`, opacity: 1, offset: .45, easing: 'ease-in' }, { transform: `translate(${Math.cos(a) * r * 1.3}px,${Math.sin(a) * r + 150}px) rotate(${(Math.random() - .5) * 220}deg)`, opacity: 0 }], { duration: 1200 + Math.random() * 400, easing: 'cubic-bezier(.1,.8,.4,1)' }).onfinish = () => h.remove(); } }
$('f').onsubmit = async e => {
  e.preventDefault(); if (state !== 'ask') return; if (locked()) { audio(); if (norm(nmNow())) visit(nmNow()); $('em').textContent = norm($('in').value) ? 'เขียนชื่อไว้แล้ว รอเที่ยงคืนนะ' : 'รอเที่ยงคืนก่อนนะ เขียนชื่อไว้รอได้เลย'; if (!calm) $('env').animate([0, -5, 5, -3, 3, 0].map(x => ({ transform: `translateX(${x}px)` })), 380); return; } const nm = $('in').value.replace(/\s+/g, ' ').trim(); if (!norm(nm)) { $('em').textContent = 'เขียนชื่อเล่นบนซองก่อนนะ'; $('in').focus(); return; }
  $('em').textContent = ''; audio(); $('in').blur(); state = 'wait'; const [u] = await Promise.all([wish(nm), document.fonts.load('500 20px Mali', 'กa').catch(() => {}), document.fonts.load('700 30px Mali', 'ก' + nm).catch(() => {})]); wc.clear(); cur = u; visit(nm, 1);
  hearts(); chime(); set('open'); await wait(1750); $('nm').textContent = 'ถึง ' + cur.name; $('rd').hidden = false; fit(true); set('read');
};
$('again').onclick = () => { cur = null; $('rd').hidden = true; $('in').value = ''; set('ask'); setTimeout(() => $('in').focus(), 500); };
addEventListener('resize', () => cur && state === 'read' && fit());

/* ---------- นับถอยหลัง ซองล็อกจนถึงเที่ยงคืนเวลาไทย ---------- */
const NY = Date.parse('2027-01-01T00:00:00+07:00'), peek = new URLSearchParams(location.search).has('nino'); let skew = 0, was = null;
const left = () => Math.ceil((NY - Date.now() - skew) / 1000), locked = () => !peek && left() > 0;
async function sync() { try { const a = Date.now(), r = await fetch(location.pathname + '?t=' + a, { method: 'HEAD', cache: 'no-store' }), d = Date.parse(r.headers.get('date')), b = Date.now(); if (d && b - a < 5000) { const k = d + 500 - (a + b) / 2; skew = Math.abs(k) > 2000 ? k : 0; tick(); } } catch (e) {} } // เทียบกับเวลาของเว็บ เผื่อนาฬิกาเครื่องไม่ตรง
function tick() {
  const s = left(), k = locked(), p = n => String(n).padStart(2, '0'), v = [s / 3600 | 0, (s / 60 | 0) % 60, s % 60];
  if (s > 0) ['hh', 'mm', 'ss'].forEach((e, i) => { const t = p(v[i]); if ($(e).textContent !== t) $(e).textContent = t; });
  $('ct').hidden = s <= 0; $('cd').hidden = s > 0;
  if (k !== was) { document.body.classList.toggle('lock', k); $('go').textContent = k ? 'เปิดได้ตอนเที่ยงคืน' : 'เปิดจดหมาย'; if (was && !k) { $('em').textContent = 'เปิดได้แล้ว Happy New Year!'; hearts(); chime(); } was = k; }
}
tick(); setInterval(tick, 250); sync(); document.addEventListener('visibilitychange', () => document.hidden || sync());

/* ---------- กล่องจดหมายของนีโน่: จดว่าใครเข้ามา และรับคำอวยพรกลับ ---------- */
const BOX = 'https://script.google.com/macros/s/AKfycbzxF8MhpO5UeJr0ayhrFVknLztTek5rNQf35hTYSWFDmDIWZ6ao_lGvp8PXpM6PbplYuQ/exec', TAG = '2027 '; // ใช้กล่องเดียวกับการ์ดคริสต์มาส แยกด้วยคำนำหน้าชื่อ
async function post(b) { const a = new AbortController(), t = setTimeout(() => a.abort(), 30000); try { return await (await fetch(BOX, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(b), signal: a.signal })).json(); } finally { clearTimeout(t); } }
const nmNow = () => $('in').value.replace(/\s+/g, ' ').trim(), been = new Set();
function visit(n, opened) { const k = n + (opened ? 1 : 0); if (peek || been.has(k)) return; been.add(k); post({ a: 'visit', n: TAG + n }).catch(() => {}); }
let writer = '', wid = '';
$('wt').oninput = () => { wid = ''; $('we').textContent = ''; $('ws').disabled = false; $('ws').textContent = 'ส่งถึงนีโน่'; };
$('wb').onclick = () => { if (writer !== cur.name) { writer = cur.name; $('wt').value = ''; $('wt').oninput(); } $('wn').textContent = 'จาก ' + writer; $('we').textContent = ''; $('wd').showModal(); $('wt').focus(); };
$('wc').onclick = () => $('wd').close();
$('wf').onsubmit = async e => {
  e.preventDefault(); const t = $('wt').value.trim().replace(/\n{3,}/g, '\n\n'), b = $('ws'); if (!t) { $('we').textContent = 'เขียนคำอวยพรก่อนนะ'; $('wt').focus(); return; } if (b.disabled) return;
  wid = wid || Array.from(crypto.getRandomValues(new Uint8Array(8)), x => x.toString(16).padStart(2, '0')).join(''); const id = wid; b.disabled = true; $('wt').readOnly = true; b.textContent = 'กำลังส่ง…'; $('we').textContent = '';
  let ok = false; try { ok = (await post({ a: 'send', n: TAG + writer, t, id })).ok; } catch (x) {}
  $('wt').readOnly = false; if (id !== wid) return; b.disabled = ok; b.textContent = ok ? 'ส่งแล้ว' : 'ส่งถึงนีโน่'; $('we').textContent = ok ? 'ส่งถึงนีโน่แล้ว ขอบคุณนะ' : 'ส่งไม่สำเร็จ เช็กอินเทอร์เน็ตแล้วลองใหม่'; if (ok) chime();
};

/* ---------- บันทึกเป็นรูป ---------- */
const pic = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
async function card(u) {
  const [bg, sh] = await Promise.all([pic('img/tall.jpg'), pic('img/sheet.webp')]), W = 1080, H = 1920, c = document.createElement('canvas'), x = c.getContext('2d'); c.width = W; c.height = H; const k = Math.max(W / bg.width, H / bg.height); x.drawImage(bg, (W - bg.width * k) / 2, (H - bg.height * k) / 2, bg.width * k, bg.height * k);
  const pw = 860, w = pw - 180; let z = 52, L; for (;; z -= 1) { L = lines(u.text, z, w); if (L.length * z * 1.72 < 900) break; } let ns = 84; const to = 'ถึง ' + u.name; ns = Math.min(ns, ns * w / tw(to, ns, 700)); const ph = 200 + ns * 1.5 + L.length * z * 1.72 + 190;
  x.translate(W / 2, H / 2 + 20); x.rotate(-.014); x.save(); x.shadowColor = 'rgba(120,40,60,.42)'; x.shadowBlur = 46; x.shadowOffsetX = 16; x.shadowOffsetY = 30; x.drawImage(sh, -pw / 2, -ph / 2, pw, ph); x.restore();
  const l = -pw / 2 + 90, put = (s, z, y, wt, col, right) => { x.font = `${wt} ${z}px Mali`; x.fillStyle = col; x.fillText(s, right ? -l - tw(s, z, wt) : l, y); }; let y = -ph / 2 + 112; put('1 January 2027', 34, y, 500, '#2b3766', 1); y += ns * 1.3 + 8; put(to, ns, y, 700, '#d4213f'); y += z * 1.9; for (const s of L) { put(s, z, y, 500, '#2b3766'); y += z * 1.72; } put('จาก นีโน่', 58, y + 38, 700, '#2b3766', 1); return c;
}
let file = null;
$('save').onclick = async () => { const b = $('save'); b.disabled = true; try { const c = await card(cur), bl = await new Promise(r => c.toBlob(r, 'image/jpeg', .92)); file = new File([bl], 'newyear-letter-2027.jpg', { type: 'image/jpeg' }); $('im').src = c.toDataURL('image/jpeg', .92); $('sv').showModal(); } finally { b.disabled = false; } };
$('sh').onclick = async () => { try { if (navigator.canShare && navigator.canShare({ files: [file] })) return await navigator.share({ files: [file] }); } catch (e) { return; } const a = document.createElement('a'); a.href = URL.createObjectURL(file); a.download = file.name; a.click(); };
$('cx').onclick = () => $('sv').close();

/* ---------- เพลง Auld Lang Syne ทำนองพื้นบ้านสกอต ตัวเลขคือจำนวนครึ่งจังหวะ ---------- */
const TUNE = 'C42 F43F41F42A42 G43F41G42A42 F43F41A42C52 D56D52 C53A41A42F42 G43F41G42A42 F43D41D42C42 F46D52 C53A41A42F42 G43F41G42D52 C53A41A42C52 D56D52 C53A41A42F42 G43F41G42A42 F43D41D42C42 F48'.split(' '), CH = ['', 'FF', 'CC', 'FF', 'BB', 'FF', 'CC', 'BC', 'FF', 'FF', 'CC', 'FF', 'BB', 'FF', 'CC', 'BC', 'FF'], NOTE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }, LH = { F: [41, 48, 53, 57], C: [36, 43, 52, 58], B: [46, 53, 58, 62] }, Q = .37;
let ac = null, bus, on = mem('music') !== 0, bar = 0, bt = 0; // เสียงกล่องดนตรี
function audio() { if (!ac) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; ac = new C(); bus = ac.createGain(); bus.gain.value = on ? .8 : 0; const cp = ac.createDynamicsCompressor(), n = ac.sampleRate * 1.8, b = ac.createBuffer(2, n, ac.sampleRate); bus.connect(cp); cp.connect(ac.destination); for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 3; } const rv = ac.createConvolver(), v = ac.createGain(); rv.buffer = b; v.gain.value = .2; bus.connect(rv); rv.connect(v); v.connect(cp); bt = ac.currentTime + 1.9; } if (ac.state !== 'running') ac.resume(); }
function key(m, t, v, z = 1.5) { const f = 440 * 2 ** ((m - 69) / 12), a = ac.createGain(); a.gain.setValueAtTime(.0001, t); a.gain.linearRampToValueAtTime(v, t + .004); a.gain.exponentialRampToValueAtTime(.0004, t + z); a.connect(bus); for (const [h, w, q] of [[1, 1, 1], [2, .16, .6], [4.02, .2, .22], [6.8, .06, .1]]) { const o = ac.createOscillator(), e = ac.createGain(); o.frequency.value = f * h; e.gain.setValueAtTime(w, t); e.gain.exponentialRampToValueAtTime(.0005, t + z * q); o.connect(e); e.connect(a); o.start(t); o.stop(t + z); } }
function chime() { if (ac && on) [77, 81, 84, 89].forEach((m, i) => key(m, ac.currentTime + .05 + i * .09, .16)); }
function music() { if (!ac || ac.state !== 'running' || document.hidden) return; if (bt < ac.currentTime) bt = ac.currentTime + .1; while (bt < ac.currentTime + 1) { let t = bt, len = 0; for (const x of TUNE[bar].match(/[A-G]\d\d/g)) { key(12 * (+x[1] + 2) + NOTE[x[0]], t, .24); t += x[2] * Q; len += +x[2]; } if (CH[bar]) [0, 1].forEach(h => LH[CH[bar][h]].forEach((m, i) => key(m + 12, bt + (h * 4 + i) * Q, i ? .06 : .1, 1.2))); bt += len * Q; bar = (bar + 1) % TUNE.length; if (!bar) bt += Q * 4; } }
setInterval(music, 200);
function mu() { $('mu').textContent = on ? 'เพลง เปิด' : 'เพลง ปิด'; $('mu').setAttribute('aria-pressed', on); }
$('mu').onclick = () => { on = ac || !on ? !on : on; audio(); if (ac) bus.gain.setTargetAtTime(on ? .8 : 0, ac.currentTime, .06); mem('music', on ? 1 : 0); mu(); }; mu();
// พรปีใหม่ เล่นจาก YouTube โหลดเมื่อกดเท่านั้น และพักเสียงกล่องดนตรีไว้
const hush = q => ac && bus.gain.setTargetAtTime(q || !on ? 0 : .8, ac.currentTime, .06);
$('ny').onclick = () => { hush(1); const f = document.createElement('iframe'); f.src = 'https://www.youtube-nocookie.com/embed/-ZoRz7bkd_Q?autoplay=1&playsinline=1&rel=0'; f.title = 'เพลงพระราชนิพนธ์ พรปีใหม่'; f.allow = 'autoplay; encrypted-media; fullscreen'; f.referrerPolicy = 'strict-origin-when-cross-origin'; f.allowFullscreen = true; $('vd').replaceChildren(f); $('yt').showModal(); };
$('yt').onclose = () => { $('vd').replaceChildren(); hush(); }; $('yx').onclick = () => $('yt').close();
document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend() : ac.resume(); });

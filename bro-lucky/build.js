// node bro-lucky/build.js : รวมหน้าเว็บของ Bro.Lucky  ที่อยู่กล่องจดหมายอยู่ใน box.txt (ว่าง = ซ่อนปุ่มอวยพรกลับ)
const fs = require('fs'), D = __dirname + '/', rd = f => fs.readFileSync(D + f, 'utf8'), box = rd('box.txt').trim();
if (box && !/^https:\/\/script\.google\.com\/macros\/s\/[\w-]+\/exec$/.test(box)) throw Error('ที่อยู่กล่องไม่ถูก');
const f = (fam, sub, r) => { const l = fam.toLowerCase(); return `@font-face{font-family:${fam};font-weight:400;font-display:swap;src:url(data:font/woff2;base64,${fs.readFileSync(`${D}../node_modules/@fontsource/${l}/files/${l}-${sub}-400-normal.woff2`).toString('base64')}) format("woff2");unicode-range:${r}}`; };
const fonts = ['Itim', 'Sriracha'].flatMap(a => [f(a, 'thai', 'U+0E01-0E5B,U+200C-200D,U+25CC'), f(a, 'latin', 'U+0000-00FF,U+2000-206F')]).join('\n');
const fill = (h, l) => l.reduce((s, [k, v]) => s.replace(k, () => v), h);
fs.writeFileSync(D + 'index.html', fill(rd('src/page.html'), [['/*URL*/', 'https://stephjos666.github.io/newyear-letter/bro-lucky/'], ['/*FONTS*/', fonts], ['/*WISHES*/', rd('src/wishes.js')], ['/*APP*/', rd('src/app.js')], ['/*BOX*/', box]]));
fs.writeFileSync(D + 'inbox.html', fill(rd('src/inbox.html'), [['/*FONTS*/', fonts], ['/*BOX*/', box]])); console.log('ok', box ? 'มีกล่อง' : 'ยังไม่มีกล่อง');

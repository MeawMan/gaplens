const katex = require('katex');
const fs = require('fs');
const items = JSON.parse(fs.readFileSync('math_in.json', 'utf8'));
let bad = 0;
const out = items.map(([k, b]) => {
  try { return katex.renderToString(b.trim(), { displayMode: k === 'disp', throwOnError: true, trust: false }); }
  catch (e) { bad++; console.error('KaTeX error:', e.message.slice(0, 160), '\n  in:', b.slice(0, 120)); return `<code>${b.replace(/</g, '&lt;')}</code>`; }
});
fs.writeFileSync('math_out.json', JSON.stringify(out));
console.error(`rendered ${items.length}, errors ${bad}`);

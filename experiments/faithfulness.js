// Deletion-faithfulness check for Satya's evidence spans (development data only unless --files is given).
// For each message and each flagged tactic: delete that tactic's highlighted spans and re-run the engine
// (does the tactic disappear? how much does the score fall?). Control: delete the same number of characters
// from random positions that do NOT overlap any highlighted span. Seeded; read-only on the detector.
// Input: --files a.tsv b.csv ... (TSV: label<TAB>text; CSV: columns text + label_final|label). Run it on the sealed test only after final_eval.py.
// NOTE: for a rule engine this checks that spans are complete and causal, not that humans find them useful.
const fs = require('fs'), path = require('path');
const { analyse } = require('../src/engine.js');
const args = process.argv.slice(2);
const fi = args.indexOf('--files');
const files = fi >= 0 ? args.slice(fi + 1) : ['train.tsv', 'samples.tsv', 'nepali.tsv', 'rewrites.tsv', 'sach_templates.tsv'].map(f => path.join(__dirname, '..', 'eval', f));
let seed = 12345; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
// minimal RFC-4180 CSV parser (quoted fields, doubled quotes, line breaks inside quotes, BOM)
function parseCsv(src) {
  if (src.charCodeAt(0) === 0xFEFF) src = src.slice(1);
  const out = []; let row = [], cur = '', q = false;
  for (let i = 0; i < src.length; i++) {
    const c = src[i];
    if (q) { if (c === '"') { if (src[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
    else if (c === '"') q = true;
    else if (c === ',') { row.push(cur); cur = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && src[i + 1] === '\n') i++; row.push(cur); cur = ''; if (row.length > 1 || row[0] !== '') out.push(row); row = []; }
    else cur += c;
  }
  if (cur !== '' || row.length) { row.push(cur); out.push(row); }
  return out;
}
const rows = [];
for (const f of files) {
  const src = fs.readFileSync(f, 'utf8');
  if (/\.csv$/i.test(f)) {                  // columns: text plus label_final (or label); scam rows only
    const t = parseCsv(src), hd = t[0].map(h => h.trim().toLowerCase());
    const ti = hd.indexOf('text'), li = hd.includes('label_final') ? hd.indexOf('label_final') : hd.indexOf('label');
    if (ti < 0 || li < 0) { console.error(`${f}: needs a "text" column and a "label_final" or "label" column`); process.exit(2); }
    for (const r of t.slice(1)) if ((r[li] || '').trim() === 'scam' && r[ti]) rows.push(r[ti]);
  } else for (const line of src.split(/\r?\n/)) {
    const i = line.indexOf('\t'); if (i < 0) continue;
    const lab = line.slice(0, i).trim(), text = line.slice(i + 1);
    if (lab === 'scam' && text) rows.push(text);
  }
}
const uniq = [...new Set(rows)];
function cut(text, spans) { const s = [...spans].sort((a, b) => b.start - a.start); let t = text; for (const x of s) t = t.slice(0, x.start) + t.slice(x.end); return t; }
let n = 0, tacticGone = 0, ctrlGone = 0, drop = 0, ctrlDrop = 0, levelDown = 0, ctrlLevelDown = 0, skipped = 0;
const order = { low: 0, caution: 1, high: 2 };
for (const text of uniq) {
  const r = analyse(text);
  for (const f of r.findings) {
    const spans = f.spans; const len = spans.reduce((a, s) => a + (s.end - s.start), 0);
    if (!len) { skipped++; continue; }
    n++;
    const a = analyse(cut(text, spans));
    if (!a.findings.some(g => g.id === f.id)) tacticGone++;
    drop += r.score - a.score; if (order[a.level] < order[r.level]) levelDown++;
    // control: remove `len` characters in random words outside highlighted spans
    const taken = new Uint8Array(text.length);
    for (const g of r.findings) for (const s of g.spans) for (let k = s.start; k < s.end; k++) taken[k] = 1;
    // whole words (runs of non-space) that do not touch any highlighted span, deleted at random until >= len characters are removed
    const words = []; const re = /\S+/g; let m;
    while ((m = re.exec(text))) { let hit = false; for (let k = m.index; k < m.index + m[0].length; k++) if (taken[k]) { hit = true; break; } if (!hit) words.push([m.index, m.index + m[0].length]); }
    const del = new Set(); let removed = 0;
    while (words.length && removed < len) { const [a0, b0] = words.splice(Math.floor(rnd() * words.length), 1)[0]; for (let k = a0; k < b0; k++) del.add(k); removed += b0 - a0; }
    const c = [...text].map((ch, k) => del.has(k) ? '' : ch).join('');
    const b = analyse(c);
    if (!b.findings.some(g => g.id === f.id)) ctrlGone++;
    ctrlDrop += r.score - b.score; if (order[b.level] < order[r.level]) ctrlLevelDown++;
  }
}
const p = x => (100 * x / n).toFixed(1) + '%';
console.log(`scam messages (unique): ${uniq.length}; tactic findings tested: ${n} (skipped without spans: ${skipped})`);
console.log(`tactic disappears after deleting its highlighted spans: ${tacticGone}/${n} (${p(tacticGone)})`);
console.log(`tactic disappears after deleting equal-length unrelated whole words: ${ctrlGone}/${n} (${p(ctrlGone)})`);
console.log(`mean score drop, highlighted vs control: ${(drop / n).toFixed(2)} vs ${(ctrlDrop / n).toFixed(2)}`);
console.log(`risk level falls, highlighted vs control: ${levelDown} (${p(levelDown)}) vs ${ctrlLevelDown} (${p(ctrlLevelDown)})`);

/* Naive Bayes over character n-grams, so it copes with Hindi, Hinglish and small spelling changes. */
function grams(text) {
  const s = ' ' + String(text).normalize('NFC').toLowerCase().replace(/\d+/g, '0').replace(/\s+/g, ' ').trim() + ' ';
  const out = new Set();
  for (let n = 3; n <= 5; n++) for (let i = 0; i + n <= s.length; i++) out.add(s.slice(i, i + n));
  return out;
}
function train(rows) {
  const counts = { scam: new Map(), ok: new Map() }, docs = { scam: 0, ok: 0 }, vocab = new Set();
  for (const [label, text] of rows) {
    docs[label]++;
    for (const g of grams(text)) { counts[label].set(g, (counts[label].get(g) || 0) + 1); vocab.add(g); }
  }
  const total = {};
  for (const k of ['scam', 'ok']) total[k] = [...counts[k].values()].reduce((a, b) => a + b, 0);
  return text => {                     // log-odds of scam; above 0 leans scam
    let odds = Math.log(docs.scam / docs.ok);
    for (const g of grams(text)) if (vocab.has(g))
      odds += Math.log((counts.scam.get(g) || 0) + 1) - Math.log(total.scam + vocab.size)
            - Math.log((counts.ok.get(g) || 0) + 1) + Math.log(total.ok + vocab.size);
    return odds;
  };
}
const parseTsv = s => s.trim().split(/\r?\n/).map(l => l.split('\t'));
if (typeof module !== 'undefined') module.exports = { train, parseTsv };

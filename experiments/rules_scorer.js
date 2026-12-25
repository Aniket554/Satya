// Reads a JSON array of strings on stdin; writes one rule-engine record per string to stdout.
// Used by the Python harness so it scores with the real engine, not a re-implementation.
const { analyse, explain } = require(process.env.SATYA_ENGINE || '../src/engine.js');
let buf = '';
process.stdin.on('data', d => buf += d).on('end', () => {
  const out = JSON.parse(buf).map(t => {
    const r = analyse(t), e = explain(r);
    return { score: r.score, level: r.level, language: r.language,
      tactics: Object.fromEntries(r.findings.map(f => [f.id, f.weight])),
      evidence: Object.fromEntries(e.items.map(i => [i.id, i.evidence])) };
  });
  process.stdout.write(JSON.stringify(out));
});

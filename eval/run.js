const fs = require('fs'), path = require('path');
const { analyse } = require('../src/engine.js'), { train, parseTsv } = require('../src/classifier.js');
const load = f => parseTsv(fs.readFileSync(f, 'utf8'));
const model = train(load(path.join(__dirname, 'train.tsv')));
const methods = {
  rules: t => analyse(t).level !== 'low',
  classifier: t => model(t) > 0,
  'either one': t => analyse(t).level !== 'low' || model(t) > 0,
};
const pct = (a, b) => b ? (100 * a / b).toFixed(0) + '%' : 'n/a';
// Pass your own files: node eval/run.js my_messages.tsv  (label<TAB>message, label is scam or ok)
const files = process.argv.slice(2).length ? process.argv.slice(2) : ['samples.tsv', 'test_v2.tsv'].map(f => path.join(__dirname, f));
for (const file of files) {
  const rows = load(file);
  console.log(path.basename(file));
  for (const [name, flags] of Object.entries(methods)) {
    const tp = rows.filter(r => r[0] === 'scam' && flags(r[1])).length, fn = rows.filter(r => r[0] === 'scam').length - tp;
    const fp = rows.filter(r => r[0] === 'ok' && flags(r[1])).length, tn = rows.filter(r => r[0] === 'ok').length - fp;
    const precision = tp / (tp + fp), recall = tp / (tp + fn), f1 = 2 * precision * recall / (precision + recall);
    console.log(`  ${name}: scams caught ${tp}/${tp + fn}, honest flagged ${fp}/${fp + tn}` +
      ` | precision ${pct(tp, tp + fp)}, recall ${pct(tp, tp + fn)}, F1 ${isNaN(f1) ? 'n/a' : f1.toFixed(2)}, false-positive rate ${pct(fp, fp + tn)}` +
      ` | TP ${tp} FP ${fp} TN ${tn} FN ${fn}`);
  }
}

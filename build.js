const fs = require('fs'), path = require('path');
const at = p => path.join(__dirname, p);
const engine = fs.readFileSync(at('src/engine.js'), 'utf8');
const version = fs.readFileSync(at('VERSION'), 'utf8').trim();
const page = fs.readFileSync(at('src/page.html'), 'utf8').replace('__SATYA_VERSION__', version).replace('/*ENGINE*/', () => engine)
  .replace('/*CLASSIFIER*/', () => fs.readFileSync(at('src/classifier.js'), 'utf8'))
  .replace('/*HYBRID*/', () => fs.readFileSync(at('src/hybrid.js'), 'utf8'))
  .replace("/*TRAIN*/''", () => JSON.stringify(fs.readFileSync(at('eval/train.tsv'), 'utf8')));
fs.mkdirSync(at('dist'), { recursive: true });
fs.writeFileSync(at('dist/satya.html'), page);
fs.writeFileSync(at('dist/index.html'), '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<style>body{margin:0}[hidden]{display:none!important}</style>\n' + page);

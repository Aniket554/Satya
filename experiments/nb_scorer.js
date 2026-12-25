// Reads {train:[[label,text],..], test:[text,..]} on stdin; writes the JS Naive Bayes log-odds for each test text.
// Only used to check that the Python re-implementation of the classifier matches src/classifier.js.
const { train } = require('../src/classifier.js');
let buf = '';
process.stdin.on('data', d => buf += d).on('end', () => {
  const { train: rows, test } = JSON.parse(buf);
  const m = train(rows);
  process.stdout.write(JSON.stringify(test.map(m)));
});

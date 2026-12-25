// Prints every rule pattern as JSON: [{tactic, label, idx, source}] — used to build the native-speaker review sheet.
const { TACTICS } = require('../../src/engine.js');
console.log(JSON.stringify(TACTICS.flatMap(t => t.patterns.map((p, idx) => ({ tactic: t.id, label: t.label, idx, source: p.source })))));

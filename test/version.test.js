// The version must be the same everywhere a reader can see it.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const read = p => fs.readFileSync(path.join(__dirname, '..', p), 'utf8');
const v = read('VERSION').trim(), short = v.split('.').slice(0, 2).join('.');
test('VERSION is shown in README, research draft, changelog and the app', () => {
  assert.match(v, /^\d+\.\d+\.\d+$/);
  assert.ok(read('README.md').includes('v' + short), 'README');
  assert.ok(read('docs/RESEARCH.md').includes('v' + short), 'docs/RESEARCH.md');
  assert.ok(new RegExp('## Version ' + short.replace('.', '\\.')).test(read('CHANGELOG.md')), 'CHANGELOG');
  assert.ok(read('src/page.html').includes('__SATYA_VERSION__'), 'page placeholder');
});

const assert = require('node:assert/strict');
const accounting = require('./accounting.js');
const cases = [
  ['formatMoney', [1234.5], '$1,234.50'],
  ['formatMoney', [0], '$0.00'],
  ['formatMoney', [1234.5, '¥', 0], '¥1,235'],
  ['formatMoney', [12.3, 'KD ', 3], 'KD 12.300'],
  ['formatMoney', [0.615], '$0.62'],
  ['formatMoney', [-0.615], '$-0.62'],
  ['formatMoney', [1234.5, '€', 2, '.', ',', '%v %s'], '1.234,50 €']
];
console.log(JSON.stringify({ node: process.version, exportedVersion: accounting.version }));
for (const [method, args, expected] of cases) {
  const actual = accounting[method](...args);
  console.log(JSON.stringify({method, args, actual, expected}));
  assert.strictEqual(actual, expected);
}

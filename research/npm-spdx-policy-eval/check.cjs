const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const npm = path.resolve(path.dirname(fs.realpathSync(process.argv[2])), '..');
assert.equal(require(path.join(npm, 'package.json')).name, 'npm');
const dir = path.join(npm, 'node_modules', 'spdx-expression-parse');
const parse = require(dir);
console.log(JSON.stringify({node:process.version, npm:require(path.join(npm,'package.json')).version,
  parser:require(path.join(dir,'package.json')).version, entry:require.resolve(dir)}));

// Fictional ordering. AND takes the lower result, OR the higher.
const names = ['hold','review','pass'];
const rules = new Map([['MIT',2],['Apache-2.0',2],['GPL-2.0-only',0],
  ['GPL-2.0-only WITH Classpath-exception-2.0',2]]);
function decide(node) {
  if (node.conjunction) {
    const left = decide(node.left), right = decide(node.right);
    if (node.conjunction === 'and') return Math.min(left,right);
    if (node.conjunction === 'or') return Math.max(left,right);
    return 1;
  }
  const key = node.license + (node.plus ? '+' : '') + (node.exception ? ' WITH ' + node.exception : '');
  return rules.get(key) ?? 1;
}
const cases = [
  ['MIT','pass'],['GPL-2.0-only','hold'],['LicenseRef-Fixture','review'],
  ['MIT AND GPL-2.0-only','hold'],['MIT OR GPL-2.0-only','pass'],
  ['(MIT OR Apache-2.0) AND GPL-2.0-only','hold'],
  ['MIT OR (Apache-2.0 AND GPL-2.0-only)','pass'],
  ['GPL-2.0-only WITH Classpath-exception-2.0','pass'],
  ['(GPL-2.0-only WITH Classpath-exception-2.0 OR MIT) AND LicenseRef-Fixture','review'],
  ['GPL-2.0-only WITH Bison-exception-2.2','review'],
  ['LicenseRef-Fixture OR GPL-2.0-only','review'],
];
let mismatches = 0;
for (const [expression,expected] of cases) {
  const ast = parse(expression);
  const actual = names[decide(ast)];
  const baseline = /MIT|Apache-2\.0/.test(expression) ? 'pass' :
    expression.includes('GPL-2.0-only') ? 'hold' : 'review';
  console.log(JSON.stringify({expression,expected,actual,baseline,ast}));
  assert.equal(actual,expected);
  mismatches += baseline !== actual;
}
console.log(JSON.stringify({cases:cases.length,mismatches}));
assert.equal(mismatches,6);

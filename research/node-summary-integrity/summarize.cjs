const fs = require('node:fs');
const [source, destination] = process.argv.slice(2);
const invalid = 'expected an array of nonnegative safe integer literals';
function summarize(text) {
  const amounts = JSON.parse(text, (key, value, context) => {
    if (typeof value === 'number' &&
        (!Number.isSafeInteger(value) || !/^(0|[1-9][0-9]*)$/.test(context.source))) {
      throw new Error(invalid);
    }
    return value;
  });
  if (!Array.isArray(amounts)) throw new Error(invalid);
  let total = 0;
  for (const amount of amounts) {
    if (typeof amount !== 'number') throw new Error(invalid);
    if (amount > Number.MAX_SAFE_INTEGER - total) throw new Error('total exceeds safe integer range');
    total += amount;
  }
  return { count: amounts.length, total };
}
try {
  const summary = summarize(fs.readFileSync(source, 'utf8'));
  fs.writeFileSync(destination, JSON.stringify(summary) + '\n');
  console.log('exported');
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}

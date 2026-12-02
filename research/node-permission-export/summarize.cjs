const fs = require('node:fs');
const [source, destination] = process.argv.slice(2);
const amounts = JSON.parse(fs.readFileSync(source, 'utf8'));
const summary = { count: amounts.length, total: amounts.reduce((a, b) => a + b, 0) };
fs.writeFileSync(destination, JSON.stringify(summary) + '\n');
console.log('exported');

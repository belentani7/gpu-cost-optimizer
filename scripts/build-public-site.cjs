'use strict';
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const out = path.join(root, '_site');
const files = [
  'docs/index.html', 'docs/calculator.js', 'docs/site.css', 'docs/site.js',
  'assets/a11y.css', 'assets/brand.css', 'assets/print.css',
  'brand/tokens.css', 'brand/tokens.json'
];
fs.rmSync(out, { recursive: true, force: true });
for (const rel of files) {
  const src = path.join(root, rel);
  const target = path.join(out, rel.replace(/^docs\//, ''));
  if (!fs.statSync(src).isFile()) throw new Error('Missing publication file: ' + rel);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.copyFileSync(src, target);
}
console.log('Public artifact: ' + files.length + ' allowlisted files');
